# Roblox Blender workflow

Use this skill to help the user prepare Roblox-oriented 3D assets with Blender on Windows.

## Before starting

- Ask for the reference image if one has not been supplied.
- Ask what the asset represents and whether the user wants a single mesh or separate editable parts.
- Clarify the intended Roblox use: static prop, avatar accessory, or rigged character. Do not assume that a static mesh is rig-ready.
- Be honest about limits: one image does not define hidden geometry, and generated meshes commonly require manual inspection.

## Workflow

1. **Plan the asset**
   - Identify the visible silhouette, major forms, and details that matter at Roblox viewing distance.
   - Decide which elements need separate materials or independent movement.
   - Keep the initial scope small enough to inspect and iterate.

2. **Generate or obtain a base mesh**
   - If Hunyuan3D is installed locally, guide the user through generating a base mesh from the reference.
   - Confirm the actual installation path and available model before writing commands.
   - Do not claim generation succeeded unless Blender or the generator reports a successful output file.

3. **Inspect in Blender**
   - Import the generated mesh.
   - Check orientation, scale, origin, normals, non-manifold areas, disconnected pieces, and thin features.
   - Preserve a source copy before destructive operations.
   - Use decimation only when needed; explain that it reduces polygon count but is not retopology.

4. **Prepare for Roblox**
   - Set a consistent scale and apply transforms.
   - Check that the mesh is suitable for the intended static or animated use.
   - Keep material and texture assignments simple and verify texture paths.
   - Export FBX, then test the result in Roblox Studio. Do not guarantee compatibility without testing.

## ChatGPT Desktop and Blender

This repository's initial scaffold does not yet provide a working MCP server or Blender bridge. Do not invent a connector, claim that ChatGPT can directly control Blender, or provide a configuration as if it were tested. If the user asks for direct control, first verify the current ChatGPT Desktop local MCP support and implement/test the bridge before describing it as available.

## Reporting

- Distinguish generated, inspected, exported, and Roblox-tested stages.
- Report exact output paths only when confirmed.
- Explain any manual Blender steps that remain.
