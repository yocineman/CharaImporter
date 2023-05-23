import sys, os
def scene_conf_loader():
    mu_path = r"Y:\tool\ND_Tools\DCC\CharaImporter"
    sys.path.append(mu_path)
    import maya_util, path_util
    import ND_lib.maya.basic as basic
    projectPath = basic.get_project_path_fullName()
    CharaSetDirConf = path_util.CharSetDirConf(projectPath)
    charsetpath = os.path.join(CharaSetDirConf.shotpath, "publish", "charSet")
    maya_util.setFrameRange(charsetpath)
    maya_util.importResolutionSetting(charsetpath)
    
    
if __name__ == '__main__':
    mu_path = r"Y:\tool\ND_Tools\DCC\CharaImporter"
    import sys
    sys.path.append(mu_path)
    import util_flat
    util_flat.scene_conf_loader()