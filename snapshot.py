import bpy
import os

# 1. Define location
# We save it in the current project directory for easy access
output_path = os.path.join(os.path.dirname(bpy.data.filepath) if bpy.data.filepath else "/tmp", "snapshot.png")

# Use current directory if running via send_script.py (which doesn't set bpy.data.filepath)
if not bpy.data.filepath:
    output_path = os.path.join(os.getcwd(), "snapshot.png")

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
