import protocol as prot
import os

def UPLOAD(filename, client_socket):
    if not os.path.isfile(filename):
        return "ERROR 404: FILE NOT FOUND"
    try:
        prot.send_status(command ="UPLOAD", file_name= filename, socket= client_socket)
        bytes_uploaded = prot.send_all(file_name = filename, socket = client_socket, command = "UPLOAD")
        status = prot.recv_status(socket=client_socket).get("status")
        if status == "HASH_MISMATCH":
            return "ERROR: MD5 mismatch"
        if status == "SUCCESS":
            return f"200 SUCCESS({bytes_uploaded} bytes uploaded)"
        return "ERROR: Upload failed"
    except:
        return "Unkown Error"

def DOWNLOAD(filename,client_socket):
    prot.send_status(command ="DOWNLOAD", file_name= filename, socket= client_socket)
    try:
        status = prot.recv_status(socket=client_socket)["status"]
        if status == "404":
            return "ERROR 404: FILE NOT FOUND"
        elif status == "SUCCESS":
            dir = prot.recv_all(socket= client_socket, directory="client_downloads")
            if dir is None:
                return "ERROR: MD5 mismatch"
            if not dir:
                return "ERROR: Transfer interrupted"
            return f"200 SUCCESS (Saved to {dir})"
        elif status == "ERROR":
            return "ERROR: File operation failed"
    except:
        return "Unkown Error"

def DELETE(filename,client_socket):
    prot.send_status(command ="DELETE", file_name= filename, socket= client_socket)
    try:
        status = prot.recv_status(socket=client_socket)["status"]
        if status  == "SUCCESS":
            return "200 DELETED"
        elif status == "404":
            return "ERROR 404: FILE NOT FOUND"
        elif status == "ERROR":
            return "ERROR: File operation failed"
    except:
        return "Unkown Error"

def DIR(directory,client_socket):
    prot.send_status(command ="DIR", file_name= directory, socket= client_socket)
    try:
        status = prot.recv_status(socket=client_socket)["status"]
        if status  == "SUCCESS":
            dir = prot.recv_message(socket= client_socket)
            return f"200 SUCCESS ({dir})"
        elif status == "404":
            return "ERROR 404: DIR NOT FOUND"
        elif status == "ERROR":
            return "ERROR: File operation failed"
    except:
        return "Unkown Error"

def INFO(filename,client_socket):
    prot.send_status(command="INFO", file_name=filename, socket=client_socket)
    try:
        status = prot.recv_status(socket=client_socket)["status"]
        if status == "SUCCESS":
            info = prot.recv_message(socket= client_socket)
            return f"200 SUCCESS ({info})"
        elif status == "404":
            return "ERROR 404: FILE NOT FOUND"
        elif status == "ERROR":
            return "ERROR: File operation failed"
    except:
        return "Unkown Error"

def TIME(filename,client_socket):
    prot.send_status(command="TIME", file_name=filename, socket=client_socket)
    try:
        status = prot.recv_status(socket=client_socket)["status"]
        if status == "SUCCESS":
            time = prot.recv_message(socket= client_socket)
            return f"200 SUCCESS ({time})"
        else:
            return "ERROR"
    except:
        return "Unkown Error"

def NAME(filename,client_socket):
    prot.send_status(command="NAME", file_name=filename, socket=client_socket)
    try:
        status = prot.recv_status(socket=client_socket)["status"]
        if status == "SUCCESS":
            time = prot.recv_message(socket= client_socket)
            return f"200 SUCCESS ({time})"
        else:
            return "ERROR"
    except:
        return "Unkown Error"

def RAND(filename,client_socket):
    prot.send_status(command="RAND", file_name=filename, socket=client_socket)
    try:
        status = prot.recv_status(socket=client_socket)["status"]
        if status == "SUCCESS":
            time = prot.recv_message(socket= client_socket)
            return f"200 SUCCESS ({time})"
        else:
            return "ERROR"
    except:
        return "Unkown Error"
def EXIT(filename,client_socket):
    try:
        prot.send_status(command="EXIT", file_name=filename, socket=client_socket)
        status = prot.recv_status(socket=client_socket).get("status")
        if status == "SUCCESS":
            return "200 SUCCESS"
        return "ERROR"
    except OSError:
        return "Unkown Error"
    finally:
        client_socket.close()

def LIST(filename,client_socket):
    prot.send_status(command="LIST", file_name=filename, socket=client_socket)
    try:
        status = prot.recv_status(socket=client_socket)["status"]
        if status == "SUCCESS":
            time = prot.recv_message(socket= client_socket)
            return f"200 SUCCESS ({time})"
        else:
            return "ERROR"
    except:
        return "Unkown Error"

def SCREENSHOT(filename,client_socket):
    prot.send_status(command ="SCREENSHOT", file_name= filename, socket= client_socket)
    try:
        status = prot.recv_status(socket=client_socket)["status"]
        if status == "404":
            return "ERROR 404: FILE NOT FOUND"
        elif status == "SUCCESS":
            dir = prot.recv_all(socket= client_socket, directory="screenshots")
            if dir is None:
                return "ERROR: MD5 mismatch"
            if not dir:
                return "ERROR: Transfer interrupted"
            return f"200 SUCCESS (Saved to {dir})"
        elif status == "ERROR":
            return "Unkown Error"
    except:
        return "Unkown Error"

def UPDATE(filename,client_socket):
    result = UPLOAD('server_functions_client_copy.py',client_socket)
    if not result.startswith("200 SUCCESS"):
        return "ERROR IN UPLOADING NEW FUNCTIONS"
    prot.send_status(command="UPDATE", file_name=filename, socket=client_socket)
    try:
        status = prot.recv_status(socket=client_socket)["status"]
        if status == "SUCCESS":
            return f"200 SUCCESS"
        else:
            return "ERROR"
    except:
        return "Unkown Error"

def INVALID_COMMAND(filename,client_socket,command):
    prot.send_status(command=command, file_name=filename, socket=client_socket)
    try:
        status = prot.recv_status(socket=client_socket)["status"]
        if status == "400":
            return "ERROR 400: INVALID COMMAND"

    except:
        return "Unkown Error"
