"""STDIO MCP server for the local Roblox Blender Bridge.

The Blender add-on performs bpy operations on Blender's main thread.
This process only sends authenticated, allowlisted JSON commands to localhost.
"""
import json
import os
import urllib.error
import urllib.request

from mcp.server.fastmcp import FastMCP

HOST = "127.0.0.1"
PORT = 8765
TOKEN_FILE = os.path.join(
    os.environ.get("LOCALAPPDATA") or os.path.expanduser("~"),
    "RobloxBlenderBridge",
    "token.txt",
)

mcp = FastMCP(
    "Roblox Blender Bridge",
    instructions=(
        "Control only the user's local Blender instance through the installed "
        "Roblox Blender Bridge add-on. Start with blender_status. Inspect the "
        "scene before modifying it. Only use the exposed allowlisted operations; "
        "never execute arbitrary code. Export only when the user requests it."
    ),
)


def _send(action: str, args: dict | None = None) -> dict:
    try:
        with open(TOKEN_FILE, "r", encoding="utf-8") as handle:
            token = handle.read().strip()
    except OSError as exc:
        raise RuntimeError(
            "Blender bridge token is missing. Enable the Roblox Blender Bridge "
            "add-on in Blender first."
        ) from exc
    if len(token) < 32:
        raise RuntimeError("Blender bridge token file is invalid.")
    payload = json.dumps({"action": action, "args": args or {}}).encode("utf-8")
    request = urllib.request.Request(
        f"http://{HOST}:{PORT}/command",
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token}",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        raise RuntimeError(
            "Cannot reach Blender. Open Blender and enable the Roblox Blender "
            "Bridge add-on. Details: " + str(exc)
        ) from exc
    if not result.get("ok"):
        raise RuntimeError(result.get("error", "Blender command failed."))
    return result["data"]


@mcp.tool()
def blender_status() -> dict:
    """Check whether Blender is running and the bridge add-on is active."""
    return _send("status")


@mcp.tool()
def blender_list_objects() -> list:
    """List objects in the current Blender scene with type, position, and dimensions."""
    return _send("list_objects")


@mcp.tool()
def blender_inspect_object(name: str = "") -> dict:
    """Inspect a named object, or the active object when name is empty."""
    return _send("inspect_object", {"name": name})


@mcp.tool()
def blender_create_primitive(kind: str = "cube", name: str = "RobloxMesh", size: float = 2.0) -> dict:
    """Create a cube, UV sphere, or cylinder in Blender. Size is in Blender units."""
    return _send("create_primitive", {"kind": kind, "name": name, "size": size})


@mcp.tool()
def blender_select_object(name: str) -> dict:
    """Select an existing Blender object by its exact name."""
    return _send("select_object", {"name": name})


@mcp.tool()
def blender_export_selected_fbx(filepath: str) -> dict:
    """Export selected objects as FBX to an absolute Windows filepath. Folder must already exist."""
    return _send("export_selected_fbx", {"filepath": filepath})


if __name__ == "__main__":
    mcp.run(transport="stdio")
