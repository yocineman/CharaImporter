import re
import maya.cmds as cmds
def post_script_main():
    top_nodes = cmds.ls(assemblies=True)
    locators = [cmds.listRelatives(x, parent=True)[0] for x in cmds.ls(type="locator")]
    top_nodes = list(set(top_nodes) - set(locators))

    sort_table = {
        "chara_IYS_GRP":["IYS"],
        "chara_TKR_GRP":["TKR"],
        "chara_NBG_GRP":["NBG"],
        "chara_SLD_GRP":["SLD"],
        "bg_GRP":["cityA", "cityB", "cityC"],
        "skyDome_GRP":[],
        "fog_GRP":[],
        "charaLGT_GRP":[],
        "nightLGT_GRP":[],
        "muzzleLGT_GRP":[],
        "smokeA_GRP":[],
        "muzzle_GRP":["muzzleNml", "muzzleNp", "MuzzleNml", "MuzzleNp"],
        "Bike_GRP":["BikeNml"],
        "bom_GRP":[],
        "bomLGR_GRP":[],
        "Gun_GRP":["GunVp9", "GunSbMcn", "GunRcRncGlt", "GunRcRnc", "GunBynIys", "GunAsRfl"],
        "Swd_GRP":["WpnHGrnd_GRP", "SwdNbg"],
        "WpnHGmd_GRP":[],
    }

    for top_node in top_nodes:
        obj_ns = top_node.split(":")
        if len(obj_ns)==1:
            continue
        obj_ns = obj_ns[0]
        for grp, ns_list in sort_table.items():
            for ns in ns_list:
                if re.search(r"{}".format(ns), obj_ns) is not None:
                    if cmds.objExists(grp):
                        try:
                            cmds.parent(top_node, grp)
                        except:
                            pass
    initial_cams = ["frontShape", "perspShape","sideShape","topShape"]
    cams = list(set(cmds.ls(type="camera"))-set(initial_cams))
    for cam in cams:
        cmds.setAttr("{}.renderable".format(cam), lock=False)
        if cmds.attributeQuery("aiUseGlobalShutter", node=cam, exists=1):
            cmds.setAttr("{}.aiUseGlobalShutter".format(cam),0)