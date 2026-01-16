import socket
import json
import sys
import os

def send_file_to_blender(filepath, host='localhost', port=9876):
    if not os.path.exists(filepath):
        print(f"Error: File '{filepath}' not found.")
        return

    with open(filepath, 'r') as f:
        code = f.read()

    payload = {
        "type": "execute_code",
        "params": {
            "code": code
        }
    }

    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect((host, port))
            s.sendall(json.dumps(payload).encode('utf-8'))
            
            # The server might take time to execute and respond
            s.settimeout(30) 
            data = s.recv(8192)
            if data:
                response = json.loads(data.decode('utf-8'))
                if response.get("status") == "success":
                    print(f"Successfully sent '{filepath}' to Blender.")
                    print("Output/Result:")
                    print(response.get("result", {}).get("result", "No output returned."))
                else:
                    print(f"Blender Error: {response.get('message')}")
            else:
                print("No response from Blender.")
    except Exception as e:
        print(f"Connection Error: {e}")
        print("Make sure Blender is running and the MCP server is started on the correct port.")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python send_script.py <script_path.py>")
        sys.exit(1)
        
    send_file_to_blender(sys.argv[1])
