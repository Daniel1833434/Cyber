import importlib
import inspect
from datetime import datetime
import random
import protocol as prot
import os
import sys
import time
import server
import pyautogui
import shutil
storage_dir = "server_upload"

def find_dirpath(dir,dir_name):
    dir_path = ""
    for root, dirs, files in os.walk(dir):
        if dir_name in dirs:
            dir_path = os.path.join(root, dir_name)
    return dir_path

def find_filepath(dir, file_name):
    file_path = ""
    for root, dirs, files in os.walk(dir):
        if file_name in files:
            file_path = os.path.join(root, file_name)
    return file_path

def str_from_dir(dir):
    dir_str = ""
    for item in os.listdir(dir):
        if os.path.isdir(fr"{dir}\{item}"):
            dir_str+= f"DIR: {item},"
        else:
            dir_str+= f"FILE : {item},"

    return dir_str

def get_cmdFunctions():
    commands = ""
    module = sys.modules[__name__]

    for name in dir(module):
        if name.endswith("_cmd"):
            func = getattr(module, name)

            if callable(func):
                commands+=(name[:-4])+", "

    return commands
def delete_dir_functions():
    module = sys.modules[__name__]
    for name in dir(module):
        if name.endswith("_cmd"):
            func = getattr(module, name)
            if callable(func):
                delattr(module,name)

def UPLOAD_cmd(filename,command, client_socket):
    param = prot.recv_all(socket=client_socket, directory=storage_dir)
    if param is None:
        prot.send_status(socket=client_socket, file_name=filename, status="HASH_MISMATCH")
        return
    if not param:
        raise ConnectionAbortedError("Client disconnected before sending file")
    prot.send_status(socket=client_socket, file_name=param, status="SUCCESS")

def DOWNLOAD_cmd(filename,command,client_socket):
    try:
        filedir,filename = filename.rsplit("/",1)
        file_path =fr"{storage_dir}/{filedir}/{filename}"
    except:
        filedir = ""
        file_path = find_filepath(storage_dir, filename)

    if not os.path.isfile(file_path):
        prot.send_status(socket=client_socket, file_name=file_path, status="404")
    else:
        try:
            with open(file_path, "rb"):
                pass
        except OSError:
            prot.send_status(socket=client_socket, file_name=file_path, status="ERROR")
            return
        prot.send_status(socket=client_socket, file_name=file_path, status="SUCCESS")
        result = prot.send_all(socket=client_socket, file_name=file_path, command=command)
        if isinstance(result, str):
            raise ConnectionAbortedError("Download could not start")

def DELETE_cmd(filename,command,client_socket):
    try:
        filedir, filename = filename.rsplit("/", 1)
        file_path = fr"{storage_dir}/{filedir}/{filename}"
    except:
        filedir = ""
        file_path = find_filepath(storage_dir, filename)

    if os.path.isfile(file_path):
        try:
            os.remove(file_path)
        except OSError:
            prot.send_status(socket=client_socket, file_name=filename, status="ERROR")
            return
        prot.send_status(socket=client_socket, file_name=filename, status="SUCCESS")
    else:
        prot.send_status(socket=client_socket, file_name=filename, status="404")

def DIR_cmd(directory,command,client_socket):
    if directory == "":
        dir_path = os.path.abspath(
            storage_dir)
    elif "/" in directory:
        parent, dir_name = directory.rsplit("/", 1)
        dir_path = os.path.join(storage_dir, parent, dir_name)
    else:
        dir_path = find_dirpath(storage_dir, directory)

    if os.path.isdir(dir_path):
        try:
            dir_str = str_from_dir(dir_path)
        except OSError:
            prot.send_status(socket=client_socket, file_name=directory, status="ERROR")
            return
        prot.send_status(socket=client_socket, file_name=directory, status="SUCCESS")
        prot.send_message(socket=client_socket, data=dir_str)
    else:
        prot.send_status(socket=client_socket, file_name=directory, status="404")

def INFO_cmd(filename,command,client_socket):
    file_path = find_filepath(storage_dir, filename)
    if file_path != "":
        try:
            time = os.path.getmtime(file_path)
            size = os.path.getsize(file_path)
        except OSError:
            prot.send_status(socket=client_socket, file_name=filename, status="ERROR")
            return
        time = datetime.fromtimestamp(time).strftime("%d-%m-%Y %H:%M:%S")
        prot.send_status(socket=client_socket, file_name=filename, status="SUCCESS")
        prot.send_message(socket=client_socket, data=f"Size: {size}, Modified: {time}")
    else:
        prot.send_status(socket=client_socket, file_name=filename, status="404")

def TIME_cmd(filename,command,client_socket):
    try:
        timestamp = time.strftime("%d-%m-%Y %H:%M:%S")
        prot.send_status(socket=client_socket, file_name=filename, status="SUCCESS")
        prot.send_message(socket=client_socket, data=timestamp)
    except:
        prot.send_status(socket=client_socket, file_name=filename, status="ERROR")

def NAME_cmd(filename,command,client_socket):
    try:
        name = server.NAME
        prot.send_status(socket=client_socket, file_name=filename, status="SUCCESS")
        prot.send_message(socket=client_socket, data= name)
    except:
        prot.send_status(socket=client_socket, file_name=filename, status="ERROR")

def RAND_cmd(filename,command,client_socket):
    try:
        rand = str(random.randint(1,10))
        prot.send_status(socket=client_socket, file_name=filename, status="SUCCESS")
        prot.send_message(socket=client_socket, data= rand)
    except:
        prot.send_status(socket=client_socket, file_name=filename, status="ERROR")

def LIST_cmd(filename,command,client_socket):
    try:
        funcs = get_cmdFunctions()
        prot.send_status(socket=client_socket, file_name=filename, status="SUCCESS")
        prot.send_message(socket=client_socket, data= funcs)
    except:
        prot.send_status(socket=client_socket, file_name=filename, status="ERROR")

def SCREENSHOT_cmd(filename,command,client_socket):
    storage_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), storage_dir)
    file_path = os.path.join(storage_path, "screenshot.png")
    try:
        os.makedirs(storage_path, exist_ok=True)
        pyautogui.screenshot().save(file_path)
    except:
        prot.send_status(socket=client_socket, file_name=file_path, status="ERROR")
        return
    prot.send_status(socket=client_socket, file_name=file_path, status="SUCCESS")
    prot.send_all(socket=client_socket, file_name=file_path, command=command)

def UPDATE_cmd(filename,command,client_socket):
    try:
        shutil.copyfile(
            "server_upload/server_functions_client_copy.py",
            "server_functions.py"
        )
        delete_dir_functions()
        importlib.reload(sys.modules[__name__])
        prot.send_status(socket=client_socket, file_name=filename, status="SUCCESS")
    except:
        prot.send_status(socket=client_socket, file_name=filename, status="ERROR")


def EXIT_cmd(filename,command,client_socket):
    prot.send_status(socket=client_socket, file_name=filename, status="SUCCESS")
    return True

def EXIT22_cmd(filename,command,client_socket):
    prot.send_status(socket=client_socket, file_name=filename, status="SUCCESS")
    return True

def INVALID_COMMAND(filename,command,client_socket):
    prot.send_status(socket=client_socket, file_name=filename, status="400")