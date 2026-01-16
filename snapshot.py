import bpy
import os

# 1. Define location
# Check if a filename was passed as an argument via send_script.py
filename = "snapshot.png"
if 'SCRIPT_ARGS' in globals() and SCRIPT_ARGS:
    filename = SCRIPT_ARGS[0]
    if not filename.endswith(".png"):
        filename += ".png"

# We save it in the current project directory for easy access
output_path = os.path.join(os.getcwd(), filename)

# 2. Configure Render
scene = bpy.context.scene
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = output_path

# 3. Perform Render (from Active Camera)
print(f"Taking snapshot from camera: {scene.camera.name if scene.camera else 'No Camera'}")
if scene.camera:
    bpy.ops.render.render(write_still=True)
    print(f"Snapshot saved to: {output_path}")
else:
    print("Error: No active camera in scene. Create one first or use Viewport snapshot.")
