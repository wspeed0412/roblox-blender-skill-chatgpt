bl_info = {
    "name": "Roblox Blender Bridge",
    "author": "wspeed0412",
    "version": (0, 1, 0),
    "blender": (3, 6, 0),
    "location": "Edit > Preferences > Add-ons",
    "description": "A localhost-only, allowlisted bridge for ChatGPT MCP tools",
    "category": "Interface",
}

import bpy
import json
import os
import queue
import secrets
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

HOST = "127.0.0.1"
PORT = 8765
MAX_BODY = 1024 * 1024
_COMMANDS = queue.Queue()
_SERVER = None
_SERVER_THREAD = None
_TIMER_REGISTERED = False
_TOKEN = None


def _config_dir():
    root = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
    path = os.path.join(root, "RobloxBlenderBridge")
    os.makedirs(path, exist_ok=True)
    return path


def _token_path():
    return os.path.join(_config_dir(), "token.txt")


def _load_or_create_token():
    path = _token_path()
    try:
        with open(path, "r", encoding="utf-8") as handle:
            token = handle.read().strip()
        if len(token) >= 32:
            return token
    except OSError:
        pass
    token = secrets.token_urlsafe(32)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(token)
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass
    return token


def _execute(action, args):
    if action == "status":
        return {
            "connected": True,
            "blender_version": bpy.app.version_string,
            "scene": bpy.context.scene.name,
            "blend_file": bpy.data.filepath or None,
            "object_count": len(bpy.context.scene.objects),
        }

    if action == "list_objects":
        return [
            {
                "name": obj.name,
                "type": obj.type,
                "location": [round(float(v), 4) for v in obj.location],
                "dimensions": [round(float(v), 4) for v in obj.dimensions],
            }
            for obj in bpy.context.scene.objects
        ]

    if action == "inspect_object":
        name = str(args.get("name", "")).strip()
        obj = bpy.data.objects.get(name) if name else bpy.context.view_layer.objects.active
        if obj is None:
            raise ValueError("Object not found. Supply a valid name or select an object.")
        return {
            "name": obj.name,
            "type": obj.type,
            "location": list(obj.location),
            "rotation_euler_degrees": [round(float(v) * 57.295779513, 3) for v in obj.rotation_euler],
            "dimensions": list(obj.dimensions),
            "scale": list(obj.scale),
            "vertices": len(obj.data.vertices) if obj.type == "MESH" else None,
            "polygons": len(obj.data.polygons) if obj.type == "MESH" else None,
            "materials": [slot.material.name if slot.material else None for slot in obj.material_slots],
        }

    if action == "create_primitive":
        kind = str(args.get("kind", "cube")).lower()
        name = str(args.get("name", "RobloxMesh")).strip()[:63] or "RobloxMesh"
        size = float(args.get("size", 2.0))
        if not 0.01 <= size <= 1000:
            raise ValueError("size must be between 0.01 and 1000 Blender units.")
        if kind == "cube":
            bpy.ops.mesh.primitive_cube_add(size=size)
        elif kind == "uv_sphere":
            bpy.ops.mesh.primitive_uv_sphere_add(radius=size / 2, segments=32, ring_count=16)
        elif kind == "cylinder":
            bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=size / 2, depth=size)
        else:
            raise ValueError("kind must be cube, uv_sphere, or cylinder.")
        obj = bpy.context.object
        obj.name = name
        return {"created": obj.name, "type": obj.type, "dimensions": list(obj.dimensions)}

    if action == "select_object":
        name = str(args.get("name", "")).strip()
        obj = bpy.data.objects.get(name)
        if obj is None:
            raise ValueError("Object not found: " + name)
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        return {"selected": obj.name}

    if action == "export_selected_fbx":
        filepath = os.path.abspath(os.path.expanduser(str(args.get("filepath", "")).strip()))
        if not filepath or not filepath.lower().endswith(".fbx"):
            raise ValueError("Provide an absolute output filepath ending in .fbx.")
        folder = os.path.dirname(filepath)
        if not os.path.isdir(folder):
            raise ValueError("Output folder does not exist: " + folder)
        selected = list(bpy.context.selected_objects)
        if not selected:
            raise ValueError("Select at least one object before exporting.")
        bpy.ops.export_scene.fbx(
            filepath=filepath,
            use_selection=True,
            apply_scale_options="FBX_SCALE_ALL",
            object_types={"MESH", "EMPTY", "ARMATURE"},
            bake_space_transform=False,
        )
        return {"exported": filepath, "objects": [obj.name for obj in selected]}

    raise ValueError("Unsupported action: " + str(action))


def _process_queue():
    while True:
        try:
            item = _COMMANDS.get_nowait()
        except queue.Empty:
            break
        try:
            item["result"] = {"ok": True, "data": _execute(item["action"], item["args"])}
        except Exception as exc:
            item["result"] = {"ok": False, "error": str(exc)}
        finally:
            item["event"].set()
    return 0.05


class _Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        # Avoid writing request data into Blender's console.
        return

    def do_POST(self):
        if self.path != "/command":
            self.send_error(404)
            return
        if self.headers.get("Origin"):
            self.send_error(403, "Browser-origin requests are not accepted.")
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self.send_error(400)
            return
        if length <= 0 or length > MAX_BODY:
            self.send_error(413)
            return
        if self.headers.get("Authorization", "") != "Bearer " + _TOKEN:
            self.send_error(401)
            return
        try:
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            action = str(payload.get("action", ""))
            args = payload.get("args", {})
            if not isinstance(args, dict):
                raise ValueError("args must be a JSON object.")
            item = {"action": action, "args": args, "event": threading.Event()}
            _COMMANDS.put(item)
            if not item["event"].wait(20):
                self.send_error(504, "Blender did not respond in time.")
                return
            body = json.dumps(item["result"]).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        except Exception as exc:
            body = json.dumps({"ok": False, "error": str(exc)}).encode("utf-8")
            self.send_response(400)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)


def _start_server():
    global _SERVER, _SERVER_THREAD, _TOKEN, _TIMER_REGISTERED
    if _SERVER is not None:
        return
    _TOKEN = _load_or_create_token()
    try:
        _SERVER = HTTPServer((HOST, PORT), _Handler)
    except OSError as exc:
        _SERVER = None
        print("[Roblox Blender Bridge] Could not bind {}:{}: {}".format(HOST, PORT, exc))
        return
    _SERVER.timeout = 0.25
    _SERVER_THREAD = threading.Thread(target=_SERVER.serve_forever, name="RobloxBlenderBridge", daemon=True)
    _SERVER_THREAD.start()
    if not _TIMER_REGISTERED:
        bpy.app.timers.register(_process_queue, first_interval=0.05, persistent=True)
        _TIMER_REGISTERED = True
    print("[Roblox Blender Bridge] Listening on {}:{} (localhost only).".format(HOST, PORT))
    print("[Roblox Blender Bridge] Token file: " + _token_path())


def _stop_server():
    global _SERVER, _SERVER_THREAD, _TIMER_REGISTERED
    if _SERVER is not None:
        _SERVER.shutdown()
        _SERVER.server_close()
        _SERVER = None
    _SERVER_THREAD = None
    if _TIMER_REGISTERED and bpy.app.timers.is_registered(_process_queue):
        bpy.app.timers.unregister(_process_queue)
    _TIMER_REGISTERED = False


def register():
    _start_server()


def unregister():
    _stop_server()


if __name__ == "__main__":
    register()
