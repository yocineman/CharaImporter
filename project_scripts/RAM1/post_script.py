#coding:utf-8
import re
import maya.cmds as cmds
def post_script_main():
    top_nodes = cmds.ls(assemblies=True)
    locators = [cmds.listRelatives(x, parent=True)[0] for x in cmds.ls(type="locator")]
    top_nodes = list(set(top_nodes) - set(locators))

    #NursedesseiNml:body_spik
    obj_name = "NursedesseiNml:body_spik"
    if cmds.objExists(obj_name) is True:
        current_frame = cmds.currentTime(q=True)
        check_attr = "twist"
        key_frame = cmds.findKeyframe("{}.{}".format(obj_name, check_attr))
        if current_frame != key_frame: #キーが打たれていればdisconnect
            src_attr = "NursedesseiNml:all_body_rot_spikJNT.message"
            dst_attr = "NursedesseiNml:body_spik.startJoint"
            if cmds.objExists(src_attr) is False:
                return
            if cmds.objExists(dst_attr) is False:
                return
            cmds.disconnectAttr(src_attr, dst_attr)

    #NursedesseiNml:body_spik
    obj_name = "NursedesseiDragon:body_spik"
    if cmds.objExists(obj_name) is True:
        current_frame = cmds.currentTime(q=True)
        check_attr = "twist"
        key_frame = cmds.findKeyframe("{}.{}".format(obj_name, check_attr))
        if current_frame != key_frame: #キーが打たれていればdisconnect
            src_attr = "NursedesseiDragon:all_body_rot_spikJNT.message"
            dst_attr = "NursedesseiDragon:body_spik.startJoint"
            if cmds.objExists(src_attr) is False:
                return
            if cmds.objExists(dst_attr) is False:
                return
            cmds.disconnectAttr(src_attr, dst_attr)

