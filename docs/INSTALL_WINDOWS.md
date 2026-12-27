# Install the local Blender bridge (Windows 11)

This first bridge is local-only. Blender listens on `127.0.0.1:8765`; it does not listen on your network. A random bearer token is created at:

`%LOCALAPPDATA%\RobloxBlenderBridge\token.txt`

Do not share that token. The bridge exposes a small allowlist of operations and does not accept arbitrary Python code.

## 1. Install the Blender add-on

1. Download `blender_addon/roblox_blender_bridge.py` from this repository.
2. Open Blender.
3. Open **Edit → Preferences → Add-ons → Install from Disk** (the exact label may vary by Blender version).
4. Select `roblox_blender_bridge.py`, install it, and enable **Roblox Blender Bridge**.
5. Keep Blender open. Its system console should report that the bridge is listening on localhost.

If port 8765 is already occupied, the add-on reports a bind error. Close the other local service or change `PORT` in both bridge files to the same unused port.

## 2. Install the MCP server

Open PowerShell in the downloaded repository folder and run:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r .\mcp_server\requirements.txt
```

Python 3.10 or newer is required. Use the full path to this virtual environment's `python.exe` in the next step.

## 3. Connect ChatGPT Desktop

In ChatGPT Desktop, open **Settings → MCP servers → Add server**. Choose **STDIO** and enter:

- **Command:** the full path to `.venv\Scripts\python.exe`
- **Arguments:** the full path to `mcp_server\server.py`

Save and restart the MCP server. In a conversation, use `/mcp` to check that the Roblox Blender tools appear. This desktop setup follows OpenAI's documented local STDIO MCP support.

Alternatively, merge the example block in `mcp_server/config.example.toml` into `%USERPROFILE%\.codex\config.toml`, replacing its placeholder paths with real absolute paths.

## 4. First connection test

With Blender open and the add-on enabled, ask ChatGPT to call `blender_status`. A successful response includes the Blender version, current scene, and object count. Then try `blender_list_objects`.

## Available operations in v0.1

- Check Blender status.
- List scene objects.
- Inspect an object or the active object.
- Create a cube, UV sphere, or cylinder.
- Select an existing object.
- Export selected objects to an FBX path whose folder already exists.

The FBX export operation writes a file to the path you specify. Confirm the path before asking it to export.

## Troubleshooting

- **Token missing:** enable the Blender add-on once; it creates the token file automatically.
- **Cannot connect:** make sure Blender is still open, the add-on is enabled, and the MCP server uses the same Windows account.
- **Port busy:** change `PORT` in both `blender_addon/roblox_blender_bridge.py` and `blender_addon/roblox_blender_bridge/__init__.py` to the same free port, then reinstall/re-enable the add-on.
- **MCP tools do not appear:** restart the server in ChatGPT Desktop and check that the command and script paths are correct.

This is an initial developer build, not yet tested against your particular Blender installation. Test with a new empty .blend file first. Keep the token private and only install code you have reviewed.
