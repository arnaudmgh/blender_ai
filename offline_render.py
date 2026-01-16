import bpy
import random
import os

# 1. Reset Scene
bpy.ops.wm.read_homefile(use_empty=True)

# 2. Render Settings (Eevee Next Strict for 4.2+)
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE_NEXT'
scene.eevee.use_raytracing = True
# Try to set resolution scale if available, otherwise ignore
try: scene.eevee.ray_tracing_options.resolution_scale = '2'
except: pass

# 3. Simple Blue Sky (Reliable)
world = bpy.data.worlds.new('World')
scene.world = world
world.use_nodes = True
nodes = world.node_tree.nodes
nodes.clear()

bg = nodes.new('ShaderNodeBackground')
bg.inputs['Color'].default_value = (0.2, 0.6, 1.0, 1.0) # Nice Sky Blue
bg.inputs['Strength'].default_value = 1.2
out = nodes.new('ShaderNodeOutputWorld')
world.node_tree.links.new(bg.outputs['Background'], out.inputs['Surface'])

# 4. Ground (Wide)
bpy.ops.mesh.primitive_plane_add(size=100)
ground = bpy.context.active_object
ground.name = 'WideGround'
# Simple ground material
g_mat = bpy.data.materials.new('GroundMat')
g_mat.use_nodes = True
g_mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.2, 0.2, 0.2, 1)
ground.data.materials.append(g_mat)

# 5. Mirror Sphere (Center)
bpy.ops.mesh.primitive_uv_sphere_add(radius=2, location=(0,0,3))
bpy.ops.object.shade_smooth()
mir = bpy.context.active_object
mir.name = 'CenterMirror'
mat = bpy.data.materials.new('Mirror')
mat.use_nodes = True
bsdf = mat.node_tree.nodes['Principled BSDF']
bsdf.inputs['Metallic'].default_value = 1.0
bsdf.inputs['Roughness'].default_value = 0.0
mir.data.materials.append(mat)

# 6. Extra Mirror Spheres (Tinted)
tints = [(1,0,0,1), (0,1,0,1), (0,0,1,1), (1,1,0,1)]
for i in range(4):
    r = random.uniform(1, 3)
    x = random.uniform(-20, 20)
    y = random.uniform(-20, 20)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(x,y,r))
    bpy.ops.object.shade_smooth()
    m = bpy.data.materials.new(f'M_{i}')
    m.use_nodes = True
    bsdf = m.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = tints[i]
    bsdf.inputs['Metallic'].default_value = 1.0
    bsdf.inputs['Roughness'].default_value = 0.0
    bpy.context.active_object.data.materials.append(m)

# 7. Glass Eggs
for i in range(4):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.5, location=(random.uniform(-15,15), random.uniform(-15,15), 2))
    egg = bpy.context.active_object
    egg.scale[2] = 1.4
    bpy.ops.object.shade_smooth()
    mat = bpy.data.materials.new(f'Glass_{i}')
    mat.use_nodes = True
    mat.use_screen_refraction = True
    bsdf = mat.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Roughness'].default_value = 0.01
    bsdf.inputs['IOR'].default_value = 1.45
    bsdf.inputs['IOR'].default_value = 1.45
    # Safe access for Transmission (Blender 4.0+ uses 'Transmission Weight')
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 1.0
    elif "Transmission" in bsdf.inputs:
        bsdf.inputs["Transmission"].default_value = 1.0
    egg.data.materials.append(mat)

# 8. M&Ms
cols = [(1,0,0,1),(0.2,0.8,0.2,1),(0.2,0.2,1,1),(1,0.5,0,1)]
for i in range(50):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.4, location=(random.uniform(-15,15), random.uniform(-15,15), 0.2))
    bpy.context.active_object.scale[2] = 0.5
    mat = bpy.data.materials.new(f'MM_{i}')
    mat.use_nodes = True
    mat.node_tree.nodes['Principled BSDF'].inputs[0].default_value = random.choice(cols)
    bpy.context.active_object.data.materials.append(mat)

# 9. Camera & Render
bpy.ops.object.camera_add(location=(30,-30,20), rotation=(1.1,0,0.785))
scene.camera = bpy.context.active_object

scene.render.resolution_x = 1200
scene.render.resolution_y = 800
scene.render.filepath = '/Users/arnaud/code_programming/blender_ai/offline_render_result.png'

print("Starting Render...")
bpy.ops.render.render(write_still=True)
print(f"Render finished: {scene.render.filepath}")
