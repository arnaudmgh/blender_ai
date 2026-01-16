import socket
import json
import sys

def send_command(command_type, params):
    host = 'localhost'
    port = 9876
    
    cmd = {
        "type": command_type,
        "params": params
    }
    
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect((host, port))
            s.sendall(json.dumps(cmd).encode('utf-8'))
            
            # Use a longer timeout for the response
            s.settimeout(10)
            data = s.recv(8192)
            if data:
                print(data.decode('utf-8'))
            else:
                print("No data received")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python client.py <command_type> [params_json]")
        sys.exit(1)
        
    cmd_type = sys.argv[1]
    cmd_params = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
    send_command(cmd_type, cmd_params)
