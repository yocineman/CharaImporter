#coding:utf-8
import sys,os
import re
import maya.cmds as cmds
sys.path.append("Y:\\tool\\ND_Tools\\DCC\\CharaImporter")
import maya_util

def search_anim(publish_path, test=False):
    if test:
        tg_dir = "test_charSet"
    else:
        tg_dir = "charSet"
    files = os.listdir(os.path.join(publish_path, tg_dir))
    char_dirs = [os.path.join(publish_path, tg_dir, f) for f in files if os.path.isdir(os.path.join(publish_path, tg_dir, f))]
    anim_dirs = [os.path.join(f, "current", "anim") for f in char_dirs if os.path.exists(os.path.join(f, "current", "anim"))]
    anim_files = []
    for anim_dir in anim_dirs:
        anim_files.extend([os.path.join(anim_dir, f) for f in os.listdir(anim_dir) if os.path.splitext(f)[-1]==".ma"])

    file_name = anim_files[1]
    if os.path.exists(file_name):
        dirname, basename = os.path.split(file_name)
        new_file_name = "{}\\test_{}".format(dirname, basename)
        new_file_name = "{}\\test_{}".format(dirname, basename)


def load_anim_connection(file_name, mode="commented"):
    with open(file_name, mode = "r") as f:
        read_lines = f.readlines()
    data_lines = []
    for read_line in read_lines[:]:
        if mode == "commented":
            if re.match("// connectAttr[a-zA-Z0-9_\'\" :;\s]*", read_line):
                _text = read_line.lstrip("// connectAttr")
                source = _text.split(" ")[0].strip("\"")
                dest = _text.split(" ")[1].strip(":\n;\"\'").replace("\";", "")
                # ns = dest.split(":")[0]
                if "blendParent" in dest:
                    continue
                anim_ns = os.path.splitext(os.path.basename(file_name))[0]
                anim_ns = anim_ns.lstrip("non_connection_").replace("anim_", "")
                anim_ns = anim_ns + "_anim"
                if anim_ns !="":
                    try:
                        cmds.connectAttr("{}:{}".format(anim_ns,source), dest)
                    except Exception as e:
                        print(e)
                        # continue
        if mode == "original":
            anim_ns = cmds.referenceQuery(file_name, referenceNode=True).rstrip(" ").rstrip("RN")
            if re.match("connectAttr[a-zA-Z0-9_\'\" :;\s]*", read_line):
                _text = read_line.lstrip("connectAttr ")
                source = _text.split(" ")[0].strip("\"")
                dest = _text.split(" ")[1].strip(":\n;\"\'").replace("\";", "")
                dest = "{}:{}".format(anim_ns,dest.split(":")[-1]).replace("_anim", "")
                # ns = dest.split(":")[0]
                if "blendParent" in dest:
                    continue
                # anim_ns = os.path.splitext(os.path.basename(file_name))[0]
                if anim_ns !="":
                    try:
                        cmds.connectAttr("{}:{}".format(anim_ns,source), "{}".format(dest))
                    except Exception as e:
                        print(e)
        # connectAttr "frontHairKA_ctrl_R_rotateX.output" ":KintaroNml:frontHairKA_ctrl_R.rotateX";
        #     data_lines.append(re.sub("connectAttr([a-zA-Z0-9_\'\" :;\s]*)", "// connectAttr$1", read_line))
        #     # data_lines.append(re.sub("connectAttr[a-zA-Z0-9_\'\" :;]", "#connectAttr[a-zA-Z0-9_\'\" :;]", read_line))
        # with open(new_file_name, mode="w") as f:
        #     f.writelines(data_lines)


# def reconnection_main(charFiles):
#     ref_ls = maya_util.listup_reference()
#     anim_ref = [x for x in ref_ls if "anim_" in x]
#     for anim_file in anim_ref:
#         load_anim_connection(anim_file[0], "commented")

def non_connection_output(file_name):
    if "non_connection_" in file_name:
        return None
    if os.path.exists(file_name):
        dirname, basename = os.path.split(file_name)
        new_file_name = "{}\\non_connection_{}".format(dirname, basename)
        print(new_file_name)
        print("######")
        with open(file_name, mode = "r") as f:
            read_lines = f.readlines()
        data_lines = []
        for read_line in read_lines[:]:
            data_lines.append(re.sub("connectAttr([a-zA-Z0-9_\'\" :;\s]*)", "// connectAttr\\1", read_line))
        with open(new_file_name, mode="w") as f:
            f.writelines(data_lines)
        return new_file_name


def replace_anim_output(file_name):
    if "non_connection_" in file_name:
        return None
    if os.path.exists(file_name):
        dirname, basename = os.path.split(file_name)
        new_file_name = "{}\\non_connection_{}".format(dirname, basename)
        with open(file_name, mode = "r") as f:
            read_lines = f.readlines()
        data_lines = []
        for read_line in read_lines[:]:
            data_lines.append(read_line.replace("/current/anim/anim_", "/current/anim/non_connection_anim_"))
        with open(new_file_name, mode="w") as f:
            f.writelines(data_lines)
        return new_file_name


def reconnection_main(charFiles, animFiles):
    non_anim_files = []
    for animFile in animFiles:
        non_anim_file = non_connection_output(animFile)
        if non_anim_file is not None:
            non_anim_files.append(non_anim_file)
    replace_anim_files = []
    for charFile in charFiles:
        replace_anim_file = replace_anim_output(charFile)
        if replace_anim_file is not None:
            replace_anim_files.append(replace_anim_file)
    maya_util.importCurrent(replace_anim_files)
    for non_anim_file in non_anim_files:
        load_anim_connection(non_anim_file)


if __name__ == '__main__':
    # publish_path = "P:\\Project\\D55\\shots\\SR\\SR005\\SR005c009\\publish"
    # file_name = "P:\\Project\\D55\\shots\\SR\\SR005\\SR005c009\\publish\\test_charSet\\KintaroNml\\current\\anim\\reconnect\\anim_KintaroNml.ma"
    # # P:\Project\D55\shots\SR\SR005\SR005c009\publish\test_charSet\KintaroNml\current\anim
    # maya_util.importAnimRemover()
    # cmds.file(file_name, i=True, ignoreVersion=True, preserveReferences=True, mergeNamespacesOnClash=False, importFrameRate=True, importTimeRange='override')
    # load_anim_connection(file_name, mode="original")
    reconnection_main()