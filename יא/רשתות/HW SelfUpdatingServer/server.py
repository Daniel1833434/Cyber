from datetime import datetime
import server_functions
import socket, os
import protocol as prot

HOST = '127.0.0.1'
PORT = 8000
ADDR = (HOST, PORT)
NAME = "Daniel's server"


if __name__ == '__main__':
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind(ADDR)
    server_socket.listen(5)

    print(f'Server listening on {HOST}:{PORT}')
    client_socket, client_addr = server_socket.accept()
    print(f'Client connected from {client_addr}')

    while True:
        try:
            status = prot.recv_status(socket = client_socket)
            if not status:
                raise ValueError("Client disconnected")
            param = status["file_name"]
            command = status["command"]

            if hasattr(server_functions, f"{command}_cmd"):
                func = getattr(server_functions, f"{command}_cmd")
                if func(param,command, client_socket) is True:
                    client_socket.close()
                    client_socket, client_addr = server_socket.accept()
                    print(f'Client connected from {client_addr}')
            else:
                server_functions.INVALID_COMMAND(param,command, client_socket)

        except (OSError, ValueError) as e:
            print(f"Unexpected error with {client_addr}: {e}")
            print(f'Server listening on {HOST}:{PORT}')
            client_socket.close()
            client_socket, client_addr = server_socket.accept()
            print(f'Client connected from {client_addr}')
            continue


    server_socket.close()
    client_socket.close()

