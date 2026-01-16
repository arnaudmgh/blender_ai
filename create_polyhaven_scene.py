import socket
import json
import time

def send_command(sock, cmd_type, params=None):
    command = {
        "type": cmd_type,
        "params": params or {}
    }
    sock.sendall(json.dumps(command).encode('utf-8'))
    
    # Receive response
    chunks = []
    while True:
        chunk = sock.recv(16384) # Larger buffer for potential asset info
        if not chunk: break
        chunks.append(chunk)
        try:
            data = b''.join(chunks).decode('utf-8')
            response = json.loads(data)
            return response
        except json.JSONDecodeError:
            continue

def main():
    host = 'localhost'
    port = 9876
    
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(60.0) # Long timeout for downloads
        sock.connect((host, port))
        
        print("Connected to Blender socket.")

        # 1. Clear Scene
        print("1. Clearing scene...")
        clear_code = "import bpy; bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(); [bpy.data.materials.remove(m) for m in bpy.data.materials]; [bpy.data.worlds.remove(w) for w in bpy.data.worlds if w.name != 'World']"
        send_command(sock, "execute_code", {"code": clear_code})

        # 2. Download Texture (Rock)
        print("2. Downloading rock texture (aerial_ground_rock)...")
        tex_res = send_command(sock, "download_polyhaven_asset", {
            "asset_id": "aerial_ground_rock",
            "asset_type": "textures",
            "resolution": "1k"
        })
        print(f"Texture result: {tex_res.get('status')}")

        # 3. Create Scene Geometry and Materials
        print("3. Creating landscape, spheres, and glass eggs...")
        geometry_code = """
import bpy
import random

# --- Render Settings (Cycles Wide Angle) ---
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
# Set device to GPU if available (Metal for Mac)
prefs = bpy.context.preferences.addons['cycles'].preferences
try:
    prefs.compute_device_type = 'METAL'
    prefs.get_devices()
except:
    pass
scene.cycles.device = 'GPU'
scene.cycles.samples = 128 # Good for viewport responsiveness
scene.cycles.use_denoising = True

# --- Simple Blue Sky (Reliable) ---
world = bpy.context.scene.world
if not world: 
    world = bpy.data.worlds.new("World")
    bpy.context.scene.world = world
world.use_nodes = True
nodes = world.node_tree.nodes
nodes.clear()
bg = nodes.new('ShaderNodeBackground')
bg.inputs['Color'].default_value = (0.2, 0.5, 0.9, 1.0) # Richer blue for Cycles
bg.inputs['Strength'].default_value = 2.0 # Higher strength for path tracing
out = nodes.new('ShaderNodeOutputWorld')
world.node_tree.links.new(bg.outputs['Background'], out.inputs['Surface'])

# --- Landscape ---
bpy.ops.mesh.primitive_plane_add(size=100, location=(0, 0, 0))
landscape = bpy.context.active_object
landscape.name = "RockyLandscape"
# Base ground material (texture applied later)
g_mat = bpy.data.materials.new('GroundMat')
g_mat.use_nodes = True
g_mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.2, 0.2, 0.2, 1)
landscape.data.materials.append(g_mat)

# --- Central Mirror Sphere ---
bpy.ops.mesh.primitive_uv_sphere_add(radius=2, location=(0, 0, 3))
mirror_sphere = bpy.context.active_object
mirror_sphere.name = "MirrorSphere"
bpy.ops.object.shade_smooth()
mat_mir = bpy.data.materials.new(name="MirrorMat")
mat_mir.use_nodes = True
bsdf = mat_mir.node_tree.nodes.get("Principled BSDF")
bsdf.inputs["Metallic"].default_value = 1.0
bsdf.inputs["Roughness"].default_value = 0.0
mirror_sphere.data.materials.append(mat_mir)

# --- 4 Extra Mirror Spheres (Tinted) ---
tints = [(1,0,0,1), (0,1,0,1), (0,0,1,1), (1,1,0,1)]
for i in range(4):
    size = random.uniform(1.0, 3.0)
    x, y = random.uniform(-20, 20), random.uniform(-20, 20)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=size, location=(x, y, size))
    s = bpy.context.active_object
    s.name = f"ExtraMirror_{i}"
    bpy.ops.object.shade_smooth()
    
    mat = bpy.data.materials.new(name=f"MirrorSimple_{i}")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = tints[i]
    bsdf.inputs["Metallic"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = 0.0
    s.data.materials.append(mat)

# --- 4 Transparent Glass Eggs ---
for i in range(4):
    x, y = random.uniform(-15, 15), random.uniform(-15, 15)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.5, location=(x, y, 2.0))
    egg = bpy.context.active_object
    egg.name = f"GlassEgg_{i}"
    egg.scale[2] = 1.4
    bpy.ops.object.shade_smooth()
    
    mat = bpy.data.materials.new(name=f"GlassMat_{i}")
    mat.use_nodes = True
    # Cycles doesn't need screen refraction settings, just transmission
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.0
    bsdf.inputs["IOR"].default_value = 1.5
    
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 1.0
    elif "Transmission" in bsdf.inputs:
        bsdf.inputs["Transmission"].default_value = 1.0

    egg.data.materials.append(mat)

# --- 50 M&M's ---
mm_colors = [(1,0,0,1), (0,0,1,1), (0,1,0,1), (1,1,0,1), (1,0.5,0,1), (0.3,0.2,0.1,1)]
for i in range(50):
    x, y = random.uniform(-15, 15), random.uniform(-15, 15)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.4, location=(x, y, 0.2))
    mm = bpy.context.active_object
    mm.scale[2] = 0.5
    mm.rotation_euler = (random.uniform(0, 3), random.uniform(0, 3), random.uniform(0, 3))
    m_mat = bpy.data.materials.new(name=f"MM_{i}")
    m_mat.use_nodes = True
    m_mat.node_tree.nodes["Principled BSDF"].inputs[0].default_value = random.choice(mm_colors)
    mm.data.materials.append(m_mat)
    bpy.ops.object.shade_smooth()

# --- Camera (Wide Angle) ---
bpy.ops.object.camera_add(location=(40, -40, 25), rotation=(1.1, 0, 0.785))
cam = bpy.context.active_object
cam.data.lens = 24  # Wide angle
bpy.context.scene.camera = cam

# --- Force View Update ---
for area in bpy.context.screen.areas:
    if area.type == 'VIEW_3D':
        area.tag_redraw()
        # Set viewport shading to Rendered to see Cycles immediately
        area.spaces.active.shading.type = 'RENDERED'

"""
        send_command(sock, "execute_code", {"code": geometry_code})

        # 4. Apply texture to landscape
        print("4. Applying texture to landscape...")
        apply_res = send_command(sock, "set_texture", {
            "object_name": "RockyLandscape",
            "texture_id": "aerial_ground_rock"
        })
        print(f"Apply texture result: {apply_res.get('status')}")

        sock.close()
        print("Scene orchestration complete.")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
