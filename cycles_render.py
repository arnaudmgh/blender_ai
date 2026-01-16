import bpy
import random
import os

# 1. Setup Scene (Rebuild to guarantee state)
bpy.ops.wm.read_homefile(use_empty=True)
scene = bpy.context.scene

# 2. Render Settings (CYCLES)
scene.render.engine = 'CYCLES'
# Set device to GPU if available, else CPU
prefs = bpy.context.preferences.addons['cycles'].preferences
try:
    prefs.compute_device_type = 'METAL' # Optimization for Mac
    prefs.get_devices()
except:
    pass
scene.cycles.device = 'GPU'
scene.cycles.samples = 256 # "Nice" quality
scene.cycles.use_denoising = True

# 3. Environment (Blue Sky)
world = bpy.data.worlds.new('World')
scene.world = world
world.use_nodes = True
n = world.node_tree.nodes
n.clear()
bg = n.new('ShaderNodeBackground')
bg.inputs['Color'].default_value = (0.2, 0.5, 0.9, 1.0) # slightly richer blue for Cycles
bg.inputs['Strength'].default_value = 2.0 # Higher strength for path tracing
out = n.new('ShaderNodeOutputWorld')
world.node_tree.links.new(bg.outputs[0], out.inputs[0])

# 4. Ground
bpy.ops.mesh.primitive_plane_add(size=100)
ground = bpy.context.active_object
g_mat = bpy.data.materials.new('Ground')
g_mat.use_nodes = True
g_mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.2, 0.2, 0.2, 1)
ground.data.materials.append(g_mat)

# 5. Mirror Sphere
bpy.ops.mesh.primitive_uv_sphere_add(radius=2, location=(0,0,3))
bpy.ops.object.shade_smooth()
mir = bpy.context.active_object
mat = bpy.data.materials.new('Mirror')
mat.use_nodes = True
mat.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 1.0
mat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.0
mir.data.materials.append(mat)

# 6. Extra Mirrors
tints = [(1,0,0,1), (0,1,0,1), (0,0,1,1), (1,1,0,1)]
for i in range(4):
    r = random.uniform(1, 3)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(random.uniform(-15,15), random.uniform(-15,15), r))
    bpy.ops.object.shade_smooth()
    m = bpy.data.materials.new(f'M_{i}')
    m.use_nodes = True
    bsdf = m.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = tints[i]
    bsdf.inputs['Metallic'].default_value = 1.0
    bsdf.inputs['Roughness'].default_value = 0.0
    bpy.context.active_object.data.materials.append(m)

# 7. Glass Eggs (Cycles handles transmission naturally)
for i in range(4):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.5, location=(random.uniform(-12,12), random.uniform(-12,12), 2))
    egg = bpy.context.active_object; egg.scale[2] = 1.4
    bpy.ops.object.shade_smooth()
    m = bpy.data.materials.new(f'G_{i}'); m.use_nodes = True
    bsdf = m.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Roughness'].default_value = 0.0
    bsdf.inputs['IOR'].default_value = 1.5
    # Correct transmission key check
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 1.0
    elif "Transmission" in bsdf.inputs:
        bsdf.inputs["Transmission"].default_value = 1.0
    egg.data.materials.append(m)

# 8. M&Ms
cols = [(1,0,0,1),(0,1,0,1),(0,0,1,1),(1,1,0,1),(1,0.5,0,1)]
for i in range(50):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.4, location=(random.uniform(-12,12), random.uniform(-12,12), 0.2))
    bpy.context.active_object.scale[2] = 0.5
    m = bpy.data.materials.new(f'MM_{i}'); m.use_nodes = True
    m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = random.choice(cols)
    bpy.context.active_object.data.materials.append(m)

# 9. Camera (Wide Angle)
bpy.ops.object.camera_add(location=(40,-40,25), rotation=(1.1,0,0.785))
cam = bpy.context.active_object
scene.camera = cam
# Widen angle: 35mm to 24mm or 18mm. Let's go 24mm for "wider"
cam.data.lens = 24 

# 10. Render
scene.render.resolution_x = 1200
scene.render.resolution_y = 800
scene.render.filepath = '/Users/arnaud/code_programming/blender_ai/cycles_render.png'

print("Rendering with Cycles...")
bpy.ops.render.render(write_still=True)
print("Done.")
