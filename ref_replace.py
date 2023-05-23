refNodes = cmds.ls(type="reference")
for i in refNodes:
    if i == 'KintaroNml:KintaroNml_animRN':
        ref= cmds.referenceQuery (i, f=True)
        new_anim_path = r"P:/Project/D55/shots/SR/SR005/SR005c009/publish/test_charSet/KintaroNml/v001/anim/anim_KintaroNml.ma"
        cmds.file(new_anim_path, loadReference = i)