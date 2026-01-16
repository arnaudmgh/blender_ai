import socket
import json
import os
import sys

def capture_screenshot(output_path, host='localhost', port=9876):
    try:
        # Connect to Blender
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(10.0)
        sock.connect((host, port))
        
        # Prepare command
        # First, ensure we're in Material Preview mode to see colors
        set_shading_code = """
for area in bpy.context.screen.areas:
    if area.type == 'VIEW_3D':
        for space in area.spaces:
            if space.type == 'VIEW_3D':
                space.shading.type = 'MATERIAL'
"""
        exec_command = {
            "type": "execute_code",
            "params": {"code": set_shading_code}
        }
        sock.sendall(json.dumps(exec_command).encode('utf-8'))
        
        # We need to receive the response for the execute_code command before sending the next one
        # but the simple recv below might be tricky. Let's send them separately or just use one connection.
        # Actually, let's just make the script more robust by handling multiple commands.
        
        chunks = []
        while True:
            chunk = sock.recv(8192)
            if not chunk: break
            chunks.append(chunk)
            try:
                if json.loads(b''.join(chunks).decode('utf-8')): break
            except: continue

        command = {
            "type": "get_viewport_screenshot",
            "params": {
                "max_size": 1024,
                "filepath": output_path,
                "format": "png"
            }
        }
        
        # Send command
        sock.sendall(json.dumps(command).encode('utf-8'))
        
        # Buffer for response
        chunks = []
        while True:
            chunk = sock.recv(8192)
            if not chunk:
                break
            chunks.append(chunk)
            
            # Check if JSON is complete
            try:
                data = b''.join(chunks)
                response = json.loads(data.decode('utf-8'))
                break
            except json.JSONDecodeError:
                continue
                
        sock.close()
        
        if response.get("status") == "success":
            print(f"Screenshot saved to: {output_path}")
            return True
        else:
            print(f"Error from Blender: {response.get('message')}")
            return False
            
    except Exception as e:
        print(f"Failed to communicate with Blender: {str(e)}")
        return False

if __name__ == "__main__":
    screenshot_path = os.path.abspath("current_scene.png")
    if capture_screenshot(screenshot_path):
        sys.exit(0)
    else:
        sys.exit(1)
