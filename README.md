# Roblox Blender Skill for ChatGPT

A Windows-focused workflow for turning a reference image into a Blender mesh and preparing an FBX export for Roblox Studio.

> **Status:** Initial ChatGPT adaptation scaffold. The original project's Blender scripts are being adapted; this repository does not yet include a complete, tested ChatGPT-to-Blender MCP bridge.

## Target setup

- Windows 11
- NVIDIA GPU with a compatible CUDA/PyTorch environment
- Blender
- ChatGPT Desktop
- Hunyuan3D-2 (optional, for local image-to-3D generation)

## Intended workflow

1. Provide a reference image and describe the intended Roblox asset.
2. Generate a base mesh locally with Hunyuan3D.
3. Import the mesh into Blender for inspection and cleanup.
4. Set scale and orientation for Roblox.
5. Export an FBX and inspect it in Roblox Studio.

A single reference image cannot specify unseen sides, and automatic image-to-3D output usually needs manual cleanup. The initial workflow creates a base mesh; it does not promise automatic separation into independently colourable parts or production-ready retopology.

## Repository layout

- `skills/roblox-blender/SKILL.md` — instructions for the ChatGPT-assisted workflow.
- `scripts/` — Blender and mesh-processing helpers (to be added and tested).
- `mcp/` — planned local bridge between ChatGPT Desktop and Blender (not yet implemented).

## Safety and local execution

Review scripts before running them. Keep model generation and Blender operations local unless you explicitly choose another service. Do not expose a local MCP server to the public internet; use the supported local connection method for your ChatGPT Desktop setup.

## Credits and license

This project adapts ideas and components from [VynoxGames/claude-roblox-blender-skill-uiverse](https://github.com/VynoxGames/claude-roblox-blender-skill-uiverse). See the upstream repository's MIT license and retain its copyright notice when redistributing upstream-derived files. New files in this repository should identify their own authorship and license clearly.
