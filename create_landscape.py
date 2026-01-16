import bpy
import random

def create_scene():
    # 1. Clear scene
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()
    
    # Clear materials and textures
    for mat in bpy.data.materials:
        bpy.data.materials.remove(mat)
    for tex in bpy.data.textures:
        bpy.data.textures.remove(tex)
    for world in bpy.data.worlds:
        if world.name != "World": # Keep default but clear it
            bpy.data.worlds.remove(world)

    # 2. Setup World (Blue Sky)
    world = bpy.data.worlds.get("World") or bpy.data.worlds.new("World")
    world.use_nodes = True
    bg_node = world.node_tree.nodes.get("Background")
    if bg_node:
        bg_node.inputs[0].default_value = (0.5, 0.7, 1.0, 1.0) # Sky Blue
        bg_node.inputs[1].default_value = 1.0 # Strength
    bpy.context.scene.world = world

    # 3. Create Rocky Landscape
    bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 0, 0))
    landscape = bpy.context.active_object
    landscape.name = "RockyLandscape"
    
    # Subdivide for displacement
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.subdivide(number_cuts=50)
    bpy.ops.object.mode_set(mode='OBJECT')
    
    # Add Displacement Modifier
    disp_mod = landscape.modifiers.new(name="Displace", type='DISPLACE')
    noise_tex = bpy.data.textures.new(name="RockNoise", type='CLOUDS')
    noise_tex.noise_scale = 1.5
    disp_mod.texture = noise_tex
    disp_mod.strength = 1.5
    
    # Smooth shading for landscape
    bpy.ops.object.shade_smooth()
    
    # Rock Material
    rock_mat = bpy.data.materials.new(name="RockMaterial")
    rock_mat.use_nodes = True
    rock_mat.diffuse_color = (0.2, 0.15, 0.1, 1.0) # Brownish Viewport
    nodes = rock_mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.15, 0.12, 0.1, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.9
    landscape.data.materials.append(rock_mat)

    # 4. Create Hanging Mirror Sphere
    bpy.ops.mesh.primitive_uv_sphere_add(radius=2, location=(0, 0, 6))
    mirror_sphere = bpy.context.active_object
    mirror_sphere.name = "MirrorSphere"
    bpy.ops.object.shade_smooth()
    
    # Mirror Material
    mirror_mat = bpy.data.materials.new(name="MirrorMaterial")
    mirror_mat.use_nodes = True
    mirror_mat.diffuse_color = (0.8, 0.8, 0.8, 1.0)
    bsdf = mirror_mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.9, 0.9, 1.0, 1.0) # Slightly cool white
    bsdf.inputs["Metallic"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = 0.05
    mirror_sphere.data.materials.append(mirror_mat)

    # 5. Lighting
    bpy.ops.object.light_add(type='SUN', location=(5, 5, 10))
    sun = bpy.context.active_object
    sun.data.energy = 5.0
    sun.rotation_euler = (0.7, 0, 0.7)

    # 6. Camera Setup
    bpy.ops.object.camera_add(location=(12, -12, 10), rotation=(1.1, 0, 0.785))
    bpy.context.scene.camera = bpy.context.active_object

if __name__ == "__main__":
    create_scene()
