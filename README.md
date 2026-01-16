# Blender AI - Remote Coding Example

This repository demonstrates how to control Blender remotely using an external editor like VS Code or **Antigravity**. It leverages the [Blender MCP](https://github.com/ahujasid/blender-mcp) server to bridge the gap between your coding environment and Blender's Python API.

## Getting Started

### Installation

When cloning this repository, ensure you include the submodules:

```bash
git clone --recursive https://github.com/your-username/blender_ai.git
```

If you have already cloned it without the submodules, run:
```bash
git submodule update --init --recursive
```

### Blender Setup

To allow the editor to communicate with Blender, you must enable the MCP server within Blender:

1.  **Open Blender.**
2.  **Go to the Scripting Workspace** (or open a Text Editor window).
3.  **Open `blender-mcp/addon.py`** from this repository inside Blender.
4.  **Run the Script** (click "Run Script" or press `Alt+P`).
    *   This starts the MCP server inside Blender's process.
    *   Check the System Console (`Window > Toggle System Console` on Windows, or start Blender from terminal on macOS/Linux) to see the server status and port.

## How to Run Scripts

The Python scripts in this repository use the `bpy` module, which is **only available inside Blender**. You cannot run them using your standard system `python`.

### Method 1: Blender Command Line (Fastest)

Run scripts directly using the Blender executable. On macOS, use:

```bash
# Run in background (headless)
/Applications/Blender.app/Contents/MacOS/Blender -b -P cycles_render.py

# Run and open Blender GUI
/Applications/Blender.app/Contents/MacOS/Blender -P cycles_render.py
```

### Method 2: From your Editor (via MCP - **Recommended**)

If you have the MCP server running in Blender (see "Blender Setup"), you can send your scripts directly to that active session using the provided runner. This is the best way to see the results immediately in the Blender 3D View.

```bash
# Send an entire script file to the active Blender session
python send_script.py cycles_render.py

# Send a script with arguments (e.g., custom filename for snapshot)
python send_script.py snapshot.py my_render_name
```

### Method 3: Direct Code Injection

You can also send small snippets of code via the base client:

```bash
python client.py execute_code '{"code": "import bpy; print(bpy.context.scene.name)"}'
```

## Workflow

1.  **Start Blender** and run the `addon.py` server as described above.
2.  **Open this project** in your editor (VS Code, Antigravity, etc.).
3.  **Run scripts** (like `create_scene.py`) from your editor. The scripts will send commands to the running Blender instance via the MCP protocol.

## Contents

- `blender-mcp/`: Submodule containing the MCP server implementation.
- `create_scene.py`: Example script to generate a basic scene.
- `create_polyhaven_scene.py`: Advanced example using Polyhaven assets.
- `cycles_render.py`: Example script to perform a Cycles render from Python.
- `offline_render.py`: Example of rendering without an active viewport.
- `snapshot.py`: Takes a PNG capture from the active camera.
- `animate_camera.py`: Creates a 10s rotation animation and renders it as an MP4.
- `send_script.py`: Local utility to send any script to an active Blender session.
