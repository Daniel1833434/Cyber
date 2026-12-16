import socket
import file_protocol_json as prot
import threading

HOST = '127.0.0.1'
PORT = 8080
ADDR = (HOST, PORT)

def handle_client(client_socket, client_addr):
    while True:
        try:
            data = prot.recv_all(socket=client_socket)

            if data == '':
                raise Exception("Client disconnected")

            if data.lower() == "quit":
                break

            prot.send_all(socket=client_socket, data=data)
        except Exception as e:
            print(e)
            print(f"Client disconnected {client_addr}")
            break

    client_socket.close()

if __name__ == '__main__':
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind(ADDR)
    server_socket.listen(5)

    while True:
        print(f'Server listening on {HOST}:{PORT}')
        client_socket, client_addr = server_socket.accept()
        threading.Thread(target=handle_client, args=(client_socket, client_addr)).start()
        print(f'Client connected from {client_addr}')


    input()