# Roblox Blender workflow

Use the local Roblox Blender Bridge MCP tools to inspect and prepare Roblox-oriented assets in Blender.

## Connection and safe use

- Start with `blender_status`. If it fails, explain that Blender must be open and the Roblox Blender Bridge add-on enabled.
- Use `blender_list_objects` to inspect the current scene before making changes.
- Use `blender_inspect_object` to inspect an object by exact name or the active object.
- The bridge exposes a fixed allowlist: status, list, inspect, create primitive, select object, and export selected FBX. Never attempt arbitrary code execution.
- Do not assume access to files, images, or folders unless the user provides a path or a tool confirms it.
- Ask before creating or changing scene objects if the user's intent is unclear.
- Ask for confirmation of the full output path before exporting an FBX.

## Current capabilities (v0.1)

- Check Blender version, active scene, file path, and object count.
- List scene object names, types, positions, and dimensions.
- Inspect object transforms, mesh vertex/polygon counts, and material slots.
- Create a cube, UV sphere, or cylinder.
- Select an object by exact name.
- Export selected objects as FBX to an existing folder.

## Image-to-3D workflow

The local Hunyuan3D generation pipeline is not connected to this bridge yet. Do not claim that an image has been converted to a mesh. When the user provides a reference image, help plan the geometry and explain that a single view cannot define hidden sides. The next implementation milestone is a local image-to-3D integration.

## Blender quality checks

- Preserve a source copy before destructive mesh edits.
- Check orientation, scale, origin, normals, disconnected components, and thin features.
- Decimation reduces polygon count; it is not retopology.
- A static mesh is not automatically rig-ready.
- The current bridge does not automatically split independently colourable parts.

## Roblox export

- Use consistent scale and apply transforms where appropriate.
- Export only the intended selected objects.
- Report the exact output path returned by Blender.
- Do not claim Roblox compatibility until the FBX has been imported and tested in Roblox Studio.

## Reporting

Distinguish clearly between inspected, modified, exported, and Roblox-tested stages. The v0.1 bridge is a developer build and has not been verified on every Blender version or Windows setup.
