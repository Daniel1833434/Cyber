from tqdm import tqdm
import os
import json

BUF_SIZE = 1024
HEADER_LEN = 6


def recv_all(**kwargs):
    client_socket = kwargs['socket']

    json_obj_len = client_socket.recv(HEADER_LEN).decode()
    if json_obj_len == '':
        return ''

    json_obj_str = client_socket.recv(int(json_obj_len)).decode()
    json_obj = json.loads(json_obj_str)

    file_name = json_obj['file_name']
    file_size = json_obj['file_size']

    if not os.path.exists('upload'):
        os.makedirs('upload')

    cwd = os.getcwd()
    file = open(fr'{cwd}\upload\{file_name}', 'wb')

    print(f'Begin Receiving File {file_name}...')

    bytes_count = 0
    while bytes_count < file_size:
        chunk = client_socket.recv(min(BUF_SIZE, file_size - bytes_count))
        file.write(chunk)
        bytes_count += len(chunk)

    print(f'{file_name} File Received, Byte Count: {bytes_count}')
    file.close()
    print(f'End Receiving File {file_name}...')
    return fr"{cwd}\upload\{file_name}"


def send_all(**kwargs):
    client_socket = kwargs['socket']
    file_name = kwargs['file_name']

    file = open(file_name, 'rb')
    file_size = os.path.getsize(file_name)
    json_obj = {
        'file_name': file_name,
        'file_size': file_size,
    }

    json_str = json.dumps(json_obj)

    client_socket.sendall(str(len(json_str)).rjust(HEADER_LEN, '0').encode())
    client_socket.sendall(json_str.encode())

    bytes_count = 0
    file_size = int(file_size)
    print('Begin Sending File...')

    while bytes_count < file_size:
        chunk = file.read(BUF_SIZE)
        client_socket.sendall(chunk)
        bytes_count += len(chunk)

    print(f'{file_name} File Sent, Byte Count: {bytes_count}')