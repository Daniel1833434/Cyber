import hashlib
import tempfile
import json
import os

from tqdm import tqdm

BUFSIZE = 2048
HEADER_LEN = 6


def recv_message(**kwargs):
    client_socket = kwargs.get('socket')
    recv_data = b''
    msg_len = client_socket.recv(HEADER_LEN).decode()

    if msg_len == '':
        return ''

    msg_len = int(msg_len)

    while len(recv_data) < msg_len:
        chunk = client_socket.recv(min(BUFSIZE, msg_len - len(recv_data)))
        if not chunk:
            raise ConnectionAbortedError("Connection closed during message transfer")
        recv_data += chunk

    print(f"received {recv_data.decode()}")
    return recv_data.decode()


def send_message(**kwargs):
    data = kwargs.get('data', "ERROR No Data Received")
    client_socket = kwargs.get('socket')

    msg_len = str(len(data)).rjust(HEADER_LEN, '0')
    send_msg = msg_len + data
    client_socket.sendall(send_msg.encode())
    print(f"sent {send_msg}")


def recv_status(**kwargs):
    client_socket = kwargs.get('socket')

    json_obj_len = client_socket.recv(HEADER_LEN).decode()

    if json_obj_len == '':
        return {}

    recv_count = 0
    full_json_str = ""

    while recv_count < int(json_obj_len):
        chunk = client_socket.recv(min(BUFSIZE, int(json_obj_len) - recv_count)).decode()
        if not chunk:
            break
        full_json_str += chunk
        recv_count += len(chunk)

    return json.loads(full_json_str)


def send_status(**kwargs):
    field = "status" if "status" in kwargs else "command"
    file_name = kwargs.get("file_name")
    client_socket = kwargs.get('socket')

    json_obj = {
        "file_name": file_name,
        field: kwargs.get(field)
    }

    json_str = json.dumps(json_obj)
    client_socket.send(str(len(json_str)).rjust(HEADER_LEN, '0').encode())
    client_socket.send(json_str.encode())


def recv_all(**kwargs):
    client_socket = kwargs.get('socket')

    json_obj_len = client_socket.recv(HEADER_LEN).decode()

    if json_obj_len == '':
        return ''

    recv_count = 0
    full_json_str = ""

    while recv_count < int(json_obj_len):
        chunk = client_socket.recv(min(BUFSIZE, int(json_obj_len) - recv_count)).decode()
        if not chunk:
            break
        full_json_str += chunk
        recv_count += len(chunk)

    json_obj = json.loads(full_json_str)

    file_name = json_obj["file_name"]
    file_size = json_obj["file_size"]

    directory = kwargs["directory"]
    os.makedirs(directory, exist_ok=True)
    destination = os.path.abspath(os.path.join(directory, os.path.basename(file_name)))

    remaining = int(file_size)
    digest = hashlib.md5()

    temp = tempfile.NamedTemporaryFile(dir=directory, delete=False)

    try:
        with temp, tqdm(total=remaining, desc="Processing") as pbar:
            while remaining > 0:
                chunk = client_socket.recv(min(BUFSIZE, remaining))
                if not chunk:
                    raise ConnectionAbortedError("Client disconnected during file transfer")

                temp.write(chunk)
                digest.update(chunk)
                remaining -= len(chunk)
                pbar.update(len(chunk))

        actual_hash = digest.hexdigest()
        matches = actual_hash == json_obj.get("hash_md5")

        ack = {
            "command": "ACK_TRANSFER",
            "params": {
                "status": "COMPLETED" if matches else "FAILED",
                "actual_hash": actual_hash
            }
        }

        send_message(socket=client_socket, data=json.dumps(ack))

        result = recv_status(socket=client_socket)
        if not result:
            raise ConnectionAbortedError("Missing transfer confirmation")

        if not matches or result.get("status") != "TRANSFER_SUCCESS":
            return None

        os.replace(temp.name, destination)
        return destination
    finally:
        if os.path.exists(temp.name):
            os.remove(temp.name)


def send_all(**kwargs):
    client_socket = kwargs.get('socket')
    file_name = kwargs.get('file_name')
    command = kwargs.get('command')

    if not os.path.exists(file_name):
        return "ERROR 404: FILE NOT FOUND"

    with open(file_name, "rb") as file:
        digest = hashlib.md5()
        chunk = file.read(BUFSIZE)
        while chunk:
            digest.update(chunk)
            chunk = file.read(BUFSIZE)

        file_size = file.tell()
        file.seek(0)

        metadata = {
            "file_name": os.path.basename(file_name),
            "file_size": str(file_size),
            "command": command,
            "hash_md5": digest.hexdigest()
        }

        send_message(socket=client_socket, data=json.dumps(metadata))

        remaining = file_size
        with tqdm(total=file_size, desc="Processing") as pbar:
            while remaining > 0:
                chunk = file.read(min(BUFSIZE, remaining))
                if not chunk:
                    raise OSError("File changed during transfer")

                client_socket.sendall(chunk)
                remaining -= len(chunk)
                pbar.update(len(chunk))

    ack = recv_status(socket=client_socket)
    if not ack:
        raise ConnectionAbortedError("Missing transfer acknowledgement")

    params = ack.get("params", {})
    verified = (
        ack.get("command") == "ACK_TRANSFER"
        and params.get("status") == "COMPLETED"
        and params.get("actual_hash") == metadata["hash_md5"]
    )

    status = "TRANSFER_SUCCESS" if verified else "TRANSFER_FAIL"
    send_status(socket=client_socket, file_name=metadata["file_name"], status=status)
    return file_size if verified else None
