import socket
import sys
import time
from ui_utils import typewriter_print

# Global variable to hold the network socket
# It starts as None so the game works perfectly offline
NETWORK_CONNECTION = None

def set_network_connection(connection):
    """
    Allows the main battle engine to plug the network socket in here.
    """
    global NETWORK_CONNECTION
    NETWORK_CONNECTION = connection

def start_server(host='0.0.0.0', port=5050):
    """
    Creates the TCP socket, waits for the remote player to connect,
    and registers the connection globally.
    """
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((host, port))
    server.listen()
    
    print("Waiting for Vinicius (or the test client) to connect...")
    connection, address = server.accept()
    print(f"Player connected from {address}!")
    
    set_network_connection(connection)
    return connection

def network_print(text, delay=0.03, is_me=True, broadcast=True):
    """
    Prints text with a typewriter effect based on visibility flags.
    
    - broadcast=True: Shows on both Screen 1 and Screen 2.
    - broadcast=False & is_me=True: Shows ONLY on Screen 1 (Host).
    - broadcast=False & is_me=False: Shows ONLY on Screen 2 (Client).
    """
    show_local = broadcast or (not broadcast and is_me)
    show_remote = broadcast or (not broadcast and not is_me)

    # --- Screen 1 (Local/Host) ---
    if show_local:
        typewriter_print(text, delay=delay)

    # --- Screen 2 (Remote/Client) ---
    global NETWORK_CONNECTION
    if NETWORK_CONNECTION and show_remote:
        try:
            message = f"PRINT|{text}\n"
            NETWORK_CONNECTION.send(message.encode('utf-8'))
            time.sleep(0.05) 
        except Exception:
            pass