import socket
import threading
import file_protocol_json as prot
import os

HOST = '127.0.0.1'
PORT = 8080
ADDR = (HOST, PORT)


if __name__ == '__main__':
    # List of files to send
    input('press any key to continue')
    file2send = ['img.png', 'img_1.png']

    thread_lst = []
    for f in file2send:
        # Check if file exists before starting thread
        if os.path.exists(f):
            client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            client_socket.connect(ADDR)
            t = threading.Thread(target=prot.send_all,
                                 kwargs={'socket':client_socket, 'file_name':f} # passing kwargs instead of args
                                 )
            t.start()
            thread_lst.append(t)
        else:
            print(f"File {f} not found, skipping.")

    for th in thread_lst:
        th.join()

    print("All client transfers ended.")
