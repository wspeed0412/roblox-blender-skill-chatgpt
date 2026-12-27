# Roblox Blender Skill for ChatGPT

A Windows-focused, local workflow for preparing Roblox-oriented 3D assets with Blender and ChatGPT Desktop.

> **Status:** v0.1 developer build. The local MCP bridge and Blender add-on are committed, but have not yet been tested on your specific Windows/Blender installation. The image-to-3D pipeline and advanced mesh cleanup are still future work.

## Target setup

- Windows 11
- Blender 3.6 or newer (FBX export availability depends on the Blender build)
- Python 3.10 or newer for the MCP server
- ChatGPT Desktop with local MCP server support
- NVIDIA GPU and Hunyuan3D (optional; not yet wired into the bridge)

## What works in the first bridge

- Check the local Blender connection.
- List scene objects and inspect an object.
- Create a cube, UV sphere, or cylinder.
- Select an existing object.
- Export selected objects to FBX.

The Blender add-on listens only on `127.0.0.1`, uses a generated bearer token, and executes a fixed allowlist of operations. It does not expose arbitrary Python execution.

## Install

Follow [the Windows installation guide](docs/INSTALL_WINDOWS.md).

Main components:

- `blender_addon/roblox_blender_bridge.py` — single-file add-on for Blender's Install from Disk workflow.
- `blender_addon/roblox_blender_bridge/__init__.py` — packaged add-on source.
- `mcp_server/server.py` — STDIO MCP server used by ChatGPT Desktop.
- `mcp_server/requirements.txt` — Python dependency.
- `mcp_server/config.example.toml` — optional Codex-host configuration example.
- `skills/roblox-blender/SKILL.md` — workflow instructions for the assistant.

## Intended 3D workflow

1. Provide a reference image and describe the desired Roblox asset.
2. Generate a base mesh locally (Hunyuan3D integration is not yet included).
3. Inspect and clean the mesh in Blender.
4. Set scale/orientation and export FBX.
5. Test the result in Roblox Studio.

A single reference image cannot define hidden geometry. Generated meshes commonly need manual cleanup. Decimation reduces polygon count but is not retopology. The current bridge does not automatically separate independently colourable parts or produce rig-ready topology.

## Credits and license

This project adapts ideas and components from [VynoxGames/claude-roblox-blender-skill-uiverse](https://github.com/VynoxGames/claude-roblox-blender-skill-uiverse). See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and retain upstream notices when redistributing upstream-derived files.
