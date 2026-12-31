#!/usr/bin/env python3
# SPDX-License-Identifier: LGPL-2.1-or-later
"""Writes "Clean look/Clean look.cfg", "Clean look/post.FCMacro" and SETTINGS.md, and the list of settings in
"Clean look off/post.FCMacro":

  make_cfg.py <folder of OpenTheme> [<FreeCAD Dark.cfg>]

The layout is in the table below. The colours are those of FreeCAD's own theme FreeCAD Dark, and over them those
of OpenTheme's OpenDark (see NOTICE). Of OpenDark.cfg only colours that FreeCAD Dark sets too and the two of the
tree are taken: nothing about sketch behaviour, navigation, drawing speed, fonts or the start page."""
import os
import re
import sys
import xml.etree.ElementTree as X

c = lambda rgb, a=255: (rgb << 8) + a  # FreeCAD keeps colours as 0xRRGGBBAA


def bars(*names):
    return {"Saved": True, "Top": ",".join(("File", "Edit", "View", "Workbench") + names)}


SETTINGS = {
    "BaseApp/Preferences/General": {"ToolbarIconSize": 20, "MenuBarIconSize": 18},
    "BaseApp/Preferences/Workbenches": {
        "WorkbenchSelectorType": 1, "WorkbenchSelectorItem": 0,
        "Ordered": "AssemblyWorkbench,PartDesignWorkbench,SketcherWorkbench,PartWorkbench,CAMWorkbench,TechDrawWorkbench",
        "Disabled": "NoneWorkbench,BIMWorkbench,DraftWorkbench,FemWorkbench,InspectionWorkbench,MaterialWorkbench,MeshWorkbench,"
                    "OpenSCADWorkbench,PointsWorkbench,ReverseEngineeringWorkbench,RobotWorkbench,SpreadsheetWorkbench,SurfaceWorkbench,TestWorkbench"},
    "BaseApp/Preferences/MainWindow": {"Theme": "Clean look", "StyleSheet": "Clean look.qss", "QtStyle": "Fusion",
                                       "OverlayActiveStyleSheet": "Clean look overlay.qss"},
    "BaseApp/Preferences/View": {
        "Simple": True, "Gradient": False, "RadialGradient": False, "UseBackgroundColorMid": False, "BackgroundColor": c(0x35383C),
        "DockOverlayHideTabBar": True},
    "BaseApp/Preferences/TreeView": {"ItemBackground": 0, "ItemBackgroundPadding": 8, "HideHeaderView": True,
                                     "HideScrollBar": True, "HideColumn": True},
    "BaseApp/MainWindow/MenuBarLeft": {"File": 0, "Edit": 1, "View": 2},
    "BaseApp/MainWindow/MenuBarRight": {"Workbench": 0},
    "BaseApp/MainWindow/Toolbars": {"File": True, "Edit": True, "View": True, "Workbench": True, "Clipboard": False, "Macro": False,
                                    "Individual Views": False, "Structure": False, "Help": False},
    "BaseApp/MainWindow/DockWindows/OverlayLeft": {"Widgets": "Model,", "Width": 320, "Transparent": True},
    "BaseApp/MainWindow/DockWindows/OverlayRight": {"Widgets": "Tasks,", "Width": 340, "Offset2": 70, "Transparent": True, "TaskShow": True},
    "Tux/PersistentToolbars/User/PartDesignWorkbench": bars("Part Design Helper Features", "Part Design Modeling Features",
                                                            "Part Design Dress-Up Features", "Part Design Transformation Features"),
    "Tux/PersistentToolbars/User/SketcherWorkbench": bars("Sketcher", "Edit Mode", "Geometries", "Constraints", "Sketcher Tools",
                                                          "B-Spline Tools", "Visual Helpers"),
    "Tux/PersistentToolbars/User/AssemblyWorkbench": bars("Assembly", "Assembly Joints"),
    "Tux/PersistentToolbars/User/PartWorkbench": bars("Solids", "Part Tools", "Boolean Tools"),
}


TYPES = {"FCBool": lambda v: v == "1", "FCInt": int, "FCUInt": int, "FCText": str}
if len(sys.argv) < 2:
    sys.exit(__doc__)
OPEN = os.path.join(sys.argv[1], "OpenDark", "OpenDark.cfg")
# Not taken from it. Shape colours: FreeCAD saves them in the model files, new parts would have light edges.
NOT = {"DefaultShapeLineColor", "DefaultShapeColor", "BackgroundColor"}
DARK = sys.argv[2] if len(sys.argv) > 2 else "/usr/share/freecad/Gui/PreferencePacks/FreeCAD Dark/FreeCAD Dark.cfg"


def read(file):
    """{(group, name): (kind, value)} of a settings file"""
    out = {}

    def walk(e, path):
        for x in e:
            if x.tag == "FCParamGroup":
                walk(x, path + [x.get("Name")])
            elif x.tag in TYPES:
                out["/".join(path), x.get("Name")] = x.tag, TYPES[x.tag](x.get("Value") if x.tag != "FCText" else x.text or "")
    walk(X.parse(file).getroot()[0], [])
    return out


def all_settings():
    """The settings with where each comes from: {(group, name): (kind, value)}, {(group, name): text}"""
    out = read(DARK)
    source = {k: "FreeCAD Dark" for k in out}
    for (path, k), v in read(OPEN).items():
        colour = v[0] == "FCUInt" or re.fullmatch("#[0-9a-fA-F]{6}", str(v[1]))
        if colour and k not in NOT and (path, k) in out:
            source[path, k] = "OpenTheme"
            out[path, k] = v
    for path, values in SETTINGS.items():
        for k, v in values.items():
            kind = "FCBool" if isinstance(v, bool) else "FCText" if isinstance(v, str) else "FCUInt" if "Color" in k or k == "ItemBackground" else "FCInt"
            out[path, k] = kind, v
            source[path, k] = "Clean look"
    return out, source


def tree(settings):
    top = X.Element("FCParameters")
    root = X.SubElement(top, "FCParamGroup", Name="Root")
    for (path, k), (kind, v) in sorted(settings.items()):
        g = root
        for n in path.split("/"):
            found = [x for x in g if x.tag == "FCParamGroup" and x.get("Name") == n]
            g = found[0] if found else X.SubElement(g, "FCParamGroup", Name=n)
        if kind == "FCText":
            X.SubElement(g, kind, Name=k).text = v
        else:
            X.SubElement(g, kind, Name=k, Value=str(int(v)))
    X.indent(top)
    return top


# The preferences dialog only takes the BaseApp part of a pack, the order of the toolbars is outside it.
MACRO = '''# SPDX-License-Identifier: LGPL-2.1-or-later
# Made by tools/make_cfg.py. FreeCAD runs this after the settings of the pack are in.
# All toolbars of a workbench in one row: FreeCAD keeps their order outside the part of the
# settings that a preference pack can change.
import FreeCAD
import FreeCADGui
from PySide import QtWidgets

for name, order in {
%s}.items():
    group = FreeCAD.ParamGet("User parameter:Tux/PersistentToolbars/User/" + name)
    group.SetBool("Saved", True)
    group.SetString("Top", order)
window = FreeCADGui.getMainWindow()
for bar in window.findChildren(QtWidgets.QToolBar):
    if bar.parent() is window:
        window.removeToolBarBreak(bar)
'''

if __name__ == "__main__":
    ALL, SOURCE = all_settings()
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(here, "Clean look", "Clean look.cfg"), "wb") as f:
        f.write(b'<?xml version="1.0" encoding="UTF-8" standalone="no" ?>\n' + X.tostring(tree(ALL), encoding="UTF-8", xml_declaration=False) + b"\n")
    print(len(ALL), "settings:", {s: list(SOURCE.values()).count(s) for s in sorted(set(SOURCE.values()))})
    order = {k.split("/")[-1]: v["Top"] for k, v in SETTINGS.items() if k.startswith("Tux/")}
    with open(os.path.join(here, "Clean look", "post.FCMacro"), "w") as f:
        f.write(MACRO % "".join("    %r:\n        %r,\n" % x for x in order.items()))
    off = os.path.join(here, "Clean look off", "post.FCMacro")
    text = open(off).read()
    whole = re.findall(r'"([^"]+)"', re.search(r"WHOLE = \((.*?)\)", text, re.S).group(1))
    some = {"Preferences/MainWindow": {"MainWindowState"}}
    for path, k in ALL:
        if path.startswith("BaseApp/") and path[8:] not in whole:
            some.setdefault(path[8:], set()).add(k)
    table = "".join("    %r: %r,\n" % (p, tuple(sorted(n))) for p, n in sorted(some.items()))
    with open(off, "w") as f:
        f.write(re.sub(r"SOME = \{.*?\n\}\n", lambda m: "SOME = {\n" + table + "}\n", text, flags=re.S))
    show = lambda kind, v: "`%s`" % ("#%08X" % v if kind == "FCUInt" else v)
    text = ("# Every setting Clean look changes\n\nMade by tools/make_cfg.py. Colours are #RRGGBBAA. Nothing else is changed: "
            "not the navigation style, units, shortcuts, sketch behaviour, recent files or window size.\n")
    for s, title in (("Clean look", "Layout, our own"), ("OpenTheme", "Colours from OpenTheme (OpenDark.cfg)"),
                     ("FreeCAD Dark", "Colours from FreeCAD's own theme FreeCAD Dark, where OpenDark has none or where we kept them")):
        keys = sorted(k for k in ALL if SOURCE[k] == s)
        text += "\n## %s (%d)\n\n| Group | Setting | Value |\n|---|---|---|\n" % (title, len(keys))
        text += "".join("| %s | %s | %s |\n" % (p, k, show(*ALL[p, k])) for p, k in keys)
    with open(os.path.join(here, "SETTINGS.md"), "w") as f:
        f.write(text)
