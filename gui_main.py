# -*- coding: utf-8 -*-

# ------------------------------
__version__ = '3.4.0'
__author__ = "kei ueda"
# ------------------------------
import os,sys
try:
    from importlib import reload
except:
    pass
import webbrowser
import subprocess
import maya.cmds as cmds
import maya.mel as mel


TOOLPATH = os.path.dirname(os.path.abspath(__file__))
sys.path.append(TOOLPATH)
print(__file__)

env_key = 'ND_TOOL_PATH_PYTHON'
ND_TOOL_PATH = os.environ.get(env_key,'Y:/tool/ND_Tools/python')
for path in ND_TOOL_PATH.split(';'):
    path = path.replace('\\','/')
    if path in sys.path: continue
    sys.path.append(path)
from maya import OpenMayaUI as omUI
from maya.app.general.mayaMixin import MayaQWidgetBaseMixin
from importlib import import_module
try:
    from PySide6.QtCore import *
    from PySide6.QtGui import *
    from PySide6.QtUiTools import QUiLoader
    import PySide6.QtWidgets as QtWidgets
    import shiboken6 as shiboken
except:
    try:
        from PySide2.QtCore import *
        from PySide2.QtGui import *
        from PySide2.QtUiTools import QUiLoader
        import PySide2.QtWidgets as QtWidgets
    except:
        from PySide.QtGui import *
        from PySide.QtCore import *
        from PySide.QtUiTools import QUiLoader
        import shiboken2 as shiboken
import ND_lib.maya.basic as basic
from. import path_util;reload(path_util)
from. import maya_util;reload(maya_util)

class CharaImporterGUI(MayaQWidgetBaseMixin, QtWidgets.QMainWindow):
    WINDOW = 'charaImporter'
    def __init__(self, parent=None):
        super(CharaImporterGUI, self).__init__(parent)
        self.check_py_version()
        self.ui_path = TOOLPATH + '\\ui\\gui.ui'
        self.projectPath = basic.get_project_path_fullName()
        self.ui = QUiLoader().load(self.ui_path)
        self.setCentralWidget(self.ui)
        self.setWindowTitle('%s %s' % (self.WINDOW, __version__))
        self.ui.import_current_btn.clicked.connect(self.import_current_btn_clicked)
        self.ui.anim_reimport_btn.clicked.connect(self.anim_reimport_btn_clicked)
        self.ui.anim_reconnect_btn.clicked.connect(self.anim_reconnect_btn_clicked)
        try:
            self.CharaSetDirConf = path_util.CharSetDirConf(self.projectPath)
        except Exception as e:
            # error! red alert
            cmds.inViewMessage(amg="Project path is not found(or wrong)...", pos='midCenter', fts=20, fade=True, fadeStayTime=1000, fadeOutTime=1000, backColor=0xAA0000, backAlpha=0.5, topLeft=True)
            print(e)
            return

        self.project = self.CharaSetDirConf.project
        self.shotpath = self.CharaSetDirConf.shotpath
        self.charsetpath = self.CharaSetDirConf.charsetpath #charSetまで test考慮済み
    
        self.project_package_path = os.path.join(os.environ['PROJECT_TOOLS_PATH'], 'scripts', 'charaImporter', 'package').replace('\\','/')
        self.project_script_path = os.path.join(os.environ['PROJECT_TOOLS_PATH'], 'scripts', 'charaImporter', 'scripts').replace('\\','/')

        self.ui.debug_chk.stateChanged.connect(self.debug_chk_changed)
        self.ui.current_line.setText(self.shotpath)
        self.ui.current_line.textChanged.connect(self.shotline_changed)
        self.ui.imp_line.setText(self.charsetpath)

        self.ui.cpp_folder_btn.clicked.connect(lambda: open_folder(self.ui.current_line.text()))
        self.ui.ip_folder_btn.clicked.connect(lambda: open_folder(self.ui.imp_line.text()))
        self.ui.set_frame_range_btn.clicked.connect(self.set_frame_range_btn_clicked)
        help_path = ('https://onedrive.live.com/redir?resid=58BD60C626427A2A%21105&authkey=%21AMSN23DVAc9fKa0&page=View&wd=target%28Shot.one%7C87b9fec2-c0df-4384-b983-f07fcf66b471%2FChara%20Importer%7C1e7b5b50-0375-4962-a218-7122ee1f209c%2F%29&wdorigin=703')
        self.ui.actionHelp_open_webbroser.triggered.connect(lambda: webbrowser.open(help_path))

        self.ui.exec_package_script_btn.clicked.connect(self.exec_post_script_btn_clicked)
        self.ui.open_project_package_folder_btn.clicked.connect(self.open_project_package_folder_btn_clicked)

        self.ui.pyloader_btn.clicked.connect(self.pyloader_btn_clicked)
        self.ui.open_project_script_folder_btn.clicked.connect(self.open_project_script_folder_btn_clicked)


        self.ui.show()

    def check_py_version(self):
        self.py_version = sys.version_info.major

    def shotline_changed(self):
        self.shotpath = self.ui.current_line.text()
        self.shotpath = self.shotpath.replace('\\','/')
        self.ui.current_line.setText(self.shotpath)
        if self.ui.debug_chk.isChecked():
            self.charsetpath = os.path.join(self.shotpath, "publish\\test_charSet").replace('\\', '/')
        elif self.ui.debug_chk.isChecked() is False:
            self.charsetpath = os.path.join(self.shotpath,"publish\\charSet").replace('\\', '/')
        self.ui.imp_line.setText(self.charsetpath)

    def debug_chk_changed(self):
        self.ui.debug_chk.isChecked()
        self.shotline_changed()


    def import_current_btn_clicked(self):
        charFiles = path_util.getCurrentFilesList(self.charsetpath, mode="ma")
        import pprint
        pprint.pprint(charFiles)
        print("--")
        animFiles = path_util.getCurrentFilesList(self.charsetpath, mode="anim")
        if self.ui.reconnect_chk.isChecked():
            from reconnect import reconnection_main;reload(reconnection_main)
            try:
                reconnection_main.reconnection_main(charFiles, animFiles)
            except Exception as e:
                print(e)
        else:
            maya_util.importCurrent(charFiles)
        if self.ui.anim_import_chk.isChecked():
            maya_util.AnimRefImporter()
        camsetpath = self.charsetpath.replace("charSet", "Cam")
        camFiles = path_util.getCamFilesList(camsetpath)
        if self.ui.camera_import_chk.isChecked():
            maya_util.importCurrent(camFiles, mode="camera")
        else:
            maya_util.referenceCurrent(camFiles, mode="camera")
        maya_util.setFrameRange(self.charsetpath)
        maya_util.importResolutionSetting(self.charsetpath)
        if os.path.exists("{}/project_scripts/{}/post_script.py".format(TOOLPATH, self.project)):
            post_module = import_module("CharaImporter.project_scripts.{}.post_script".format(self.project))
            reload(post_module)
            post_module.post_script_main()
        # cameraが複数ある場合はサブウインドウを開く
        _camera_list = cmds.ls(type='camera')
        _camera_list = [camera for camera in _camera_list if cmds.getAttr(camera + '.orthographic') == 0]
        camera_list = []
        for camera in _camera_list:
            camera_transform = cmds.listRelatives(camera, parent=True)
            if camera_transform:
                camera_list.append(camera_transform[0])
        camera_list.remove('persp')
        if len(camera_list) > 1:
            camera_list_window = CameraListWindows(self)
            camera_list_window.show()
        print("import done!!")

    def set_frame_range_btn_clicked(self):
        maya_util.setFrameRange(self.charsetpath)


    def anim_reimport_btn_clicked(self):
        # store animlayer io_set
        io_list = []
        animlayer_objs = []
        animlayer_objs.extend(cmds.ls('*_AnimLayer*'))
        animlayer_objs.extend(cmds.ls('*:*_AnimLayer*'))
        for animlayer_obj in animlayer_objs:
            inner_set = cmds.listConnections(animlayer_obj, plugs=True, c=True, s=True, d=False)
            if inner_set is None:
                continue
            for i in range(len(inner_set)/2):
                io_list.append([inner_set[i*2], inner_set[i*2+1]])

            outer_set = cmds.listConnections(animlayer_obj, plugs=True, c=True, s=False, d=True)
            if outer_set is None:
                continue
            for i in range(len(outer_set)/2):
                io_list.append([outer_set[i*2+1], outer_set[i*2]])

        maya_util.importAnimRemover()
        animFiles = path_util.getCurrentFilesList(self.charsetpath, mode="anim")
        maya_util.importCurrent(animFiles)

        # restore 
        for out_attr, in_attr in io_list:
            if cmds.isConnected(out_attr, in_attr):
                continue
            if out_attr.split('.')[-1] in ['translateX', 'translateY', 'translateZ']:
                out_attr = out_attr.replace('.translate', '.translate.translate')
            elif out_attr.split('.')[-1] in ['rotateX', 'rotateY', 'rotateZ']:
                out_attr = out_attr.replace('.rotate', '.rotate.rotate')
            cmds.connectAttr(in_attr, out_attr, f=True)


    def anim_reconnect_btn_clicked(self):
        maya_util.importAnimRemover()
        animFiles = path_util.getCurrentFilesList(self.charsetpath, mode="anim")
        for animFile in animFiles:
            namespace = os.path.basename(animFile).split(".")[0]
            cmds.file(animFile, r=True, namespace=namespace, mergeNamespacesOnClash=False, ignoreVersion=True)
        from. import replace_importer;reload(replace_importer)
        for animFile in animFiles:
            replace_importer.load_modified_anim(animFile)


    def exec_post_script_btn_clicked(self):
        tg_ext_lst = ['py', 'mel']
        if os.path.exists(self.project_package_path):
            files = os.listdir(self.project_package_path)
            if files:
                files.sort()
            else:
                return
            for file in files:
                if file.split('.')[-1] not in tg_ext_lst:
                    continue
                if file.split('.')[-1] == 'py':
                    print(file, self.py_version)
                    if self.py_version == 2:
                        import imp
                        try:
                            f, filename, desc = imp.find_module(file[:-3], [self.project_package_path])
                            imp.load_module(file[:-3], f, filename, desc)
                        except Exception as e:
                            print(e)
                    else:
                        try:
                            import importlib
                            importlib.import_module('{}.{}'.format(file[:-3], file[:-3]))
                        except Exception as e:
                            print(e)
                elif file.split('.')[-1] == 'mel':
                    print(file, 'mel')
                    try:
                        mel.eval('source "{}/{}"'.format(self.project_package_path, file))
                    except:
                        pass


    def pyloader_btn_clicked(self):
        from Utility.ScriptLoader import gui_main; reload(gui_main)
        gui_main.runs()

    def open_project_package_folder_btn_clicked(self):
        if os.path.exists(self.project_package_path):
            open_folder(self.project_package_path)
        else:
            project_package_path = os.path.dirname(self.project_package_path)
            open_folder(project_package_path)


    def open_project_script_folder_btn_clicked(self):
        if os.path.exists(self.project_script_path):
            open_folder(self.project_script_path)
        else:
            project_script_path = os.path.dirname(self.project_script_path)
            open_folder(project_script_path)


    def close_exists_window(self):
        ptr = omUI.MQtUtil.mainWindow()
        if ptr is not None:
            child_list = shiboken.wrapInstance(
                int(ptr), QtWidgets.QMainWindow).children()
            for c in child_list[:]:
                if self.__class__.__name__ == c.__class__.__name__:
                    try:
                        c.close()
                    except Exception as e:
                        print(e)


class CameraListWindows(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super(CameraListWindows, self).__init__(parent)
        self.setWindowTitle('Camera List')
        self.setGeometry(100, 100, 300, 200)
        # 画面中央に配置 #QdesktopwidgetはQtWidgets.QApplicationの中にある
        screen_rect_width = 1920
        screen_rect_height = 1080
        x = (screen_rect_width - self.width()) / 2
        y = (screen_rect_height - self.height()) / 2
        self.move(int(x), int(y))

        self.layout = QtWidgets.QVBoxLayout(self)
        self.list_widget = QtWidgets.QListWidget(self)
        # orthographic cameraは除外
        # shapeではなくtransformを取得
        _camera_list = cmds.ls(type='camera')
        _camera_list = [camera for camera in _camera_list if cmds.getAttr(camera + '.orthographic') == 0]
        camera_list = []
        for camera in _camera_list:
            camera_transform = cmds.listRelatives(camera, parent=True)
            if camera_transform:
                camera_list.append(camera_transform[0])
        camera_list.remove('persp')

        for camera in camera_list:
            # item = QtWidgets.QListWidgetItem(camera)
            checked = QtWidgets.QCheckBox(camera)
            item = QtWidgets.QListWidgetItem()
            item.setSizeHint(checked.sizeHint())
            self.list_widget.addItem(item)
            self.list_widget.setItemWidget(item, checked)
            item.setFlags(item.flags() | Qt.ItemIsUserCheckable) 
        self.list_widget.setSelectionMode(QtWidgets.QAbstractItemView.NoSelection)
        self.layout.addWidget(self.list_widget)
        self.setLayout(self.layout)
        self.textline = QtWidgets.QLabel(self)
        self.textline.setText("残しておきたいカメラにチェックを入れてください。\n*カメラがリファレンスの場合は削除はされずrenderableが0になります。")    
        self.delete_btn = QtWidgets.QPushButton('Delete Other Cameras', self)
        self.delete_btn.clicked.connect(self.delete_btn_clicked)
        self.layout.addWidget(self.textline)
        self.layout.addWidget(self.delete_btn)

    def delete_btn_clicked(self):
        selected_items = []
        for i in range(self.list_widget.count()):
            item = self.list_widget.item(i)
            checkbox = self.list_widget.itemWidget(item)
            if checkbox.isChecked():
                selected_items.append(item.text())

        if len(selected_items) == 0:
            cmds.inViewMessage(amg="カメラが選択されていません", pos='midCenter', fts=20, fade=True, fadeStayTime=1000, fadeOutTime=1000, backColor=0xAA0000, backAlpha=0.5, topLeft=True)
            return
        if len(selected_items) > 1:
            cmds.inViewMessage(amg="カメラは一つだけ選択してください", pos='midCenter', fts=20, fade=True, fadeStayTime=1000, fadeOutTime=1000, backColor=0xAA0000, backAlpha=0.5, topLeft=True)
            return

        for i in range(self.list_widget.count()):
            item = self.list_widget.item(i)
            item_text = self.list_widget.itemWidget(item).text()
            checkbox = self.list_widget.itemWidget(item)
            if checkbox.isChecked():
                continue
            else:
                # delete rendersetteing camera
                camera = item_text
                # cameraがreferenceの場合は削除できないので、renderableを0にする
                if cmds.referenceQuery(camera, isNodeReferenced=True):
                    cmds.setAttr(camera + ".renderable", 0)
                else:
                    cmds.delete(camera)

        self.close()


def open_folder(path):
    subprocess.call("explorer {}".format(path.replace("/", "\\")))

def runs():
    app = QtWidgets.QApplication.instance()
    if app is None:
        app = QtWidgets.QApplication(sys.argv)
    ui = CharaImporterGUI()
    ui.show()
    return True

if __name__ == '__main__':
    sys.path.append('Y:/tool/ND_Tools/DCC')
    runs()
