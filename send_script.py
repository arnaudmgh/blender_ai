import socket
import json
import sys
import os

def send_file_to_blender(filepath, args, host='localhost', port=9876):
    if not os.path.exists(filepath):
        print(f"Error: File '{filepath}' not found.")
        return

    with open(filepath, 'r') as f:
        code = f.read()

    # Prepend arguments as global variables
    injection = f"SCRIPT_ARGS = {json.dumps(args)}\n"
    injection += f"WORKING_DIR = {json.dumps(os.getcwd())}\n"
    code = injection + code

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
                    # The response message is nested in the result dict
                    res_obj = response.get("result", {})
                    output = res_obj.get("result", "No output returned.")
                    print(f"Successfully sent '{filepath}' to Blender.")
                    if output.strip():
                        print("Blender Output:")
                        print(output)
                else:
                    print(f"Blender Error: {response.get('message')}")
            else:
                print("No response from Blender.")
    except Exception as e:
        print(f"Connection Error: {e}")
        print("Make sure Blender is running and the MCP server is started on the correct port.")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python send_script.py <script_path.py> [arg1 arg2 ...]")
        sys.exit(1)
        
    script_path = sys.argv[1]
    script_args = sys.argv[2:]
    send_file_to_blender(script_path, script_args)
