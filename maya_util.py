#coding:utf-8
import os,sys
try:
    from importlib import reload
except:
    pass
import re
import maya.cmds as cmds
from importlib import import_module
try:
    from importlib import reload
except:
    pass
import shiboken2
from maya import OpenMayaUI as omUI

def importAnimRemover():
    toplist = cmds.ls(assemblies=True)
    dellist = ['persp','front','side','top']
    for x in dellist:
        if x in toplist:
            toplist.remove(x)
    ns_list = []
    for top in toplist:
        ns_list.append(top.split(':')[0])

    for ns in ns_list:
        animCurve = ['animCurveTA', 'animCurveTL', 'animCurveTT', 'animCurveTU']
        allAnimNodes = cmds.ls(type=animCurve)
        for animNode in allAnimNodes:
            # print animNode
            if not cmds.objExists(animNode+'.asset'):
                continue
            _asset = cmds.getAttr(animNode+'.asset')
            if ns == _asset:
                cmds.delete(animNode)

    reference_list = cmds.ls(rf=True)
    for ref_obj in reference_list:
        ref_path = cmds.referenceQuery(ref_obj,filename=True)
        ref_file = ref_path.split('/')[-1]
        if '_anim' in ref_file or 'anim_' in ref_file:
            cmds.file(ref_path, rr=True)

def importCurrent(char_files, mode="chara"):
    if mode=="chara":
        exist_ns_list = cmds.namespaceInfo(ls=True)
        for char_file in char_files:
            ns = char_file.split("/")[-1].replace(".ma", "")
            if ns in exist_ns_list:
                print(u"重複するネームスペース {}がシーン内に見つかったため、{}はインポートされません".format(ns, char_file))
                continue
            try:
                cmds.file(char_file, i=True, ignoreVersion=True, preserveReferences=True, mergeNamespacesOnClash=False, importFrameRate=True, importTimeRange='override')
            except Exception as e:
                print(e)
    if mode=="camera":
        camShapes = cmds.ls(ca=True)
        def_cam_list = [
            "frontShape", "perspShape", "sideShape",
            "topShape", "leftShape", "backShape", "bottomShape",
            "front1Shape", "persp1Shape", "side1Shape", "top1Shape"]
        for def_cam in def_cam_list:
            if def_cam in camShapes:
                if cmds.objExists(def_cam):
                    cmds.setAttr(def_cam+".renderable", False)
        for char_file in char_files:
            try:
                _cam = cmds.file(char_file, i=True, ignoreVersion=True, preserveReferences=True, mergeNamespacesOnClash=False, importFrameRate=True, importTimeRange='override')
                cmds.setAttr(_cam[0]+".renderable", True)
            except Exception as e:
                print(e)
                
def referenceCurrent(char_files, mode="chara"):
    if mode=="camera":
        camShapes = cmds.ls(ca=True)
        def_cam_list = [
            "frontShape", "perspShape", "sideShape",
            "topShape", "leftShape", "backShape", "bottomShape",
            "front1Shape", "persp1Shape", "side1Shape", "top1Shape"]
        for def_cam in def_cam_list:
            if def_cam in camShapes:
                if cmds.objExists(def_cam):
                    cmds.setAttr(def_cam+".renderable", False)
        for char_file in char_files:
            try:
                # 名前は変えずにリファレンスで読み込む
                _cam = cmds.file(char_file, r=True, ignoreVersion=True, preserveReferences=True, mergeNamespacesOnClash=False, namespace=":")
                cmds.setAttr(_cam[0]+".renderable", True)
            except Exception as e:
                print(e)


def AnimRefImporter():
    reference_list = cmds.ls(rf=True)
    for ref_obj in reference_list:
        print(ref_obj)
        try:
            ref_path = cmds.referenceQuery(ref_obj,filename=True)
            ref_file = ref_path.split('/')[-1]
            print(ref_file)
            if '_anim' in ref_file or 'anim_' in ref_file:
                # print(cmds.referenceEdit(ref_file, r=True))
                cmds.file(ref_path, rr=True)
                cmds.file(ref_path, i=True, ignoreVersion=True, preserveReferences=True, mergeNamespacesOnClash=False, importFrameRate=True, importTimeRange='override')
        except:
            pass


def setFrameRange(charsetpath):
    sceneConfPath =  os.path.join(charsetpath, 'sceneConf.txt')
    if not os.path.exists(sceneConfPath):
        print("sceneConfPath:{} is not exists...".format(sceneConfPath))
        return
    with open(sceneConfPath, 'r') as f:
        startF = float(f.readline())
        endF = float(f.readline())
    cmds.setAttr('defaultRenderGlobals.startFrame', startF)
    cmds.setAttr('defaultRenderGlobals.endFrame', endF)
    cmds.playbackOptions(min=startF, max=endF, ast=startF, aet=endF)


def importResolutionSetting(charsetpath):
    if not os.path.exists(os.path.join(charsetpath, "resolutionConf.txt")):
        print("resolutionConf.txt is not exists...")
        return
    with open(os.path.join(charsetpath, "resolutionConf.txt").replace("\\", "/"), "r") as f:
        width = float(f.readline())
        height = float(f.readline())
        cmds.setAttr("defaultResolution.width", width)
        cmds.setAttr("defaultResolution.height", height)


def listup_reference():
    ref_ns = cmds.ls(references=True)
    if u'sharedReferenceNode' in ref_ns:
        ref_ns.remove(u'sharedReferenceNode')
    ref_list = [cmds.referenceQuery(x, filename=True)[0] for x in ref_ns]
    return ref_list