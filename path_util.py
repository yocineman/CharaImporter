# -*- coding: utf-8 -*-

import os
import re
import sys
import subprocess

try:
    from importlib import import_module
except:
    pass

env_key = 'ND_TOOL_PATH_PYTHON'
ND_TOOL_PATH = os.environ.get(env_key,'Y:/tool/ND_Tools/python')
for path in ND_TOOL_PATH.split(';'):
    path = path.replace('\\','/')
    if path in sys.path: continue
    sys.path.append(path)
#------------------------------------
import ND_lib.util.path as util_path

def getFiles (path):
    file_dirs = os.listdir(path)
    files = [os.path.join(path,file_dir).replace("\\", "/") for file_dir in file_dirs if os.path.isfile(os.path.join(path, file_dir).replace('\\', '/'))]
    return files


def getDirs(path):
    file_dirs = os.listdir(path)
    dirs = [file_dir for file_dir in file_dirs if os.path.isdir(os.path.join(path, file_dir).replace('\\', '/'))]
    return dirs


def getchar_list(charsetpath):
    charsetpath = charsetpath.replace("\\", "/")
    if not os.path.exists(charsetpath):
        raise ValueError('char is not exported')
    char_list = getDirs(charsetpath)
    return char_list


def getCurrentFilesList(charsetpath, mode="ma"):
    charsetpath = charsetpath.replace("\\", "/")
    char_list = getchar_list(charsetpath)

    ignore_list = []
    ignore_file = os.path.join(charsetpath, 'ignore.txt')
    if os.path.exists(ignore_file):
        with open(ignore_file, 'r') as f:
            ignore_list.extend([s.strip() for s in f.readlines()])
    for ignore in ignore_list:
        for char in char_list:
            if ignore in char:
                try:
                    char_list.remove(char)
                except:
                    pass

    currentFiles = []
    if mode=="ma":
        for char in char_list:
            if "non_connection_" in char:
                continue
            if os.path.exists(os.path.join(charsetpath, char, "current")):
                _currentFile = getFiles(os.path.join(charsetpath, char, "current"))
            else:
                _currentFile = []
            currentFile = []
            for _file in _currentFile:
                if ".txt" in _file or "non_connection_" in _file:
                    continue
                currentFile.append(_file)
            currentFiles.extend(currentFile)
    elif mode=="anim":
        for char in char_list:
            if os.path.exists(os.path.join(charsetpath, char, "current", "anim")):
                currentFile = getFiles(os.path.join(charsetpath, char, "current", "anim"))
                currentFiles.extend(currentFile)
    return currentFiles


def getCamFilesList(camsetpath):
    camsetpath = os.path.join(camsetpath.replace("\\", "/"), "current")
    if not os.path.exists(camsetpath):
        camsetpath = camsetpath.replace('\\cam', '')
        if not os.path.exists(camsetpath):
            raise ValueError('camera is not exported')
    camFiles = [os.path.join(camsetpath,file_name) for file_name in os.listdir(camsetpath) if str(file_name).split(".")[-1] in ["ma", "mb"]]
    return camFiles


def open_folder(path):
    subprocess.call("explorer {}".format(path.replace("/", "\\")))


class CharSetDirConf(object):
    def __init__ (self, inputPath):
        try:
            print(inputPath)
            self.inputPath = inputPath
            path_dic = util_path.get_path_dic(inputPath)
            import pprint
            pprint.pprint(path_dic)
            project_name = path_dic['project_name']
            publish_root = path_dic['publish_root']
            self.project = project_name
            self.shotpath = publish_root.split('/publish')[0]
            self.charsetpath = os.path.join(self.shotpath, 'publish', 'charSet').replace('\\', '/')
        except Exception as e:
            print(e)
            print("##")
            print(u"working folderのパースに失敗しました。\n"
                  +u"ワークフォルダがpublish_root下に設定されている必要があります。\n"
                  +u"プロジェクトのフォルダ構成が特殊な場合があります。")
