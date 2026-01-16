import bpy

# Clear existing objects
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

# Clear existing materials to avoid name conflicts like "BlueMaterial.001"
for mat in bpy.data.materials:
    bpy.data.materials.remove(mat)

# Create Blue Cube
bpy.ops.mesh.primitive_cube_add(size=2, location=(-2, 0, 0))
cube = bpy.context.active_object
cube.name = "BlueCube"

blue_mat = bpy.data.materials.new(name="BlueMaterial")
blue_mat.use_nodes = True
blue_mat.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (0, 0, 1, 1) # RGBA Blue
blue_mat.diffuse_color = (0, 0, 1, 1) # Viewport color
cube.data.materials.append(blue_mat)

# Create Red Sphere
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(2, 0, 0))
sphere = bpy.context.active_object
sphere.name = "RedSphere"

red_mat = bpy.data.materials.new(name="RedMaterial")
red_mat.use_nodes = True
red_mat.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (1, 0, 0, 1) # RGBA Red
red_mat.diffuse_color = (1, 0, 0, 1) # Viewport color
sphere.data.materials.append(red_mat)
