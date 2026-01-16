import bpy
import os
import math

# 1. Configuration
seconds = 10
fps = 24
total_frames = seconds * fps
output_filename = "rotation_animation.mp4"

# Handle injection from send_script.py
base_dir = WORKING_DIR if 'WORKING_DIR' in globals() else os.getcwd()
output_path = os.path.join(base_dir, output_filename)

# 2. Setup Scene
scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = total_frames
scene.render.fps = fps

# 3. Setup Animation (Rotating Empty)
# We use an Empty at the center and parent the camera to it
# This makes rotation much easier than calculating trig for the camera path

# Remove existing animation rig if it exists
if "CameraRotationRig" in bpy.data.objects:
    bpy.data.objects.remove(bpy.data.objects["CameraRotationRig"], do_unlink=True)

# Create Empty
bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0, 0, 0))
rig = bpy.context.active_object
rig.name = "CameraRotationRig"

# Parent Camera to rig
if scene.camera:
    cam = scene.camera
    # Store original parent if needed, but here we just re-parent
    cam.parent = rig
    # We don't change camera location, assuming it's already staged.
    # If it's at world origin, we should move it out so it can orbit.
    if cam.location.length < 0.1:
        cam.location = (0, -15, 5)
        # Point at origin
        for constraint in cam.constraints:
            cam.constraints.remove(constraint)
        track = cam.constraints.new(type='TRACK_TO')
        track.target = rig
        track.track_axis = 'TRACK_NEGATIVE_Z'
        track.up_axis = 'UP_Y'
else:
    print("Error: No active camera found. Please create one.")
    # Fallback: create a camera
    bpy.ops.object.camera_add(location=(0, -15, 5))
    cam = bpy.context.active_object
    scene.camera = cam
    cam.parent = rig
    track = cam.constraints.new(type='TRACK_TO')
    track.target = rig
    track.track_axis = 'TRACK_NEGATIVE_Z'
    track.up_axis = 'UP_Y'

# 4. Keyframing
rig.rotation_euler[2] = 0
rig.keyframe_insert(data_path="rotation_euler", index=2, frame=1)

rig.rotation_euler[2] = math.radians(360)
rig.keyframe_insert(data_path="rotation_euler", index=2, frame=total_frames + 1)

# Set interpolation to linear for smooth continuous rotation
for fcurve in rig.animation_data.action.fcurves:
    for kp in fcurve.keyframe_points:
        kp.interpolation = 'LINEAR'

# 5. Render Settings (FFmpeg / H.264)
scene.render.image_settings.file_format = 'FFMPEG'
scene.render.ffmpeg.format = 'MPEG4'
scene.render.ffmpeg.codec = 'H264'
scene.render.ffmpeg.constant_rate_factor = 'MEDIUM'
scene.render.ffmpeg.ffmpeg_preset = 'GOOD'
scene.render.filepath = output_path

# 6. Execute Render
print(f"Starting animation render: {total_frames} frames...")
print(f"Output will be saved to: {output_path}")

# Note: This might block the MCP server for a while
bpy.ops.render.render(animation=True)

print("Animation render complete!")
