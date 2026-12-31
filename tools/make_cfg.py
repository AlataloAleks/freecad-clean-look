#!/usr/bin/env python3
# SPDX-License-Identifier: LGPL-2.1-or-later
"""Writes "Clean look/Clean look.cfg", "Clean look/post.FCMacro" and SETTINGS.md, and the list of settings in
"Clean look off/post.FCMacro". The layout is in the table below; all other colours are those of FreeCAD's own theme FreeCAD Dark."""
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
    "BaseApp/Preferences/MainWindow": {"Theme": "Clean look", "StyleSheet": "Clean look.qss", "QtStyle": "FreeCAD",
                                       "OverlayActiveStyleSheet": "Clean look overlay.qss"},
    "BaseApp/Preferences/View": {
        "Simple": True, "Gradient": False, "RadialGradient": False, "UseBackgroundColorMid": False, "BackgroundColor": c(0x3F3F3F),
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
DARK = sys.argv[1] if len(sys.argv) > 1 else "/usr/share/freecad/Gui/PreferencePacks/FreeCAD Dark/FreeCAD Dark.cfg"


def with_dark():
    """The settings of FreeCAD Dark, then those of this pack. {(group, name): (kind, value)}"""
    out = {}

    def walk(e, path):
        for x in e:
            if x.tag == "FCParamGroup":
                walk(x, path + [x.get("Name")])
            else:
                out["/".join(path), x.get("Name")] = x.tag, TYPES[x.tag](x.get("Value") if x.tag != "FCText" else x.text or "")
    walk(X.parse(DARK).getroot()[0], [])
    for path, values in SETTINGS.items():
        for k, v in values.items():
            kind = "FCBool" if isinstance(v, bool) else "FCText" if isinstance(v, str) else "FCUInt" if "Color" in k or k == "ItemBackground" else "FCInt"
            out[path, k] = kind, v
    return out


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
    ALL = with_dark()
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(here, "Clean look", "Clean look.cfg"), "wb") as f:
        f.write(b'<?xml version="1.0" encoding="UTF-8" standalone="no" ?>\n' + X.tostring(tree(ALL), encoding="UTF-8", xml_declaration=False) + b"\n")
    print(sum(len(v) for v in SETTINGS.values()), "layout settings,", len(ALL), "with the colours of FreeCAD Dark")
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
    show = lambda kind, k, v: "`%s`" % ("#%08X" % v if kind == "FCUInt" else v)
    mine = {(p, k) for p, v in SETTINGS.items() for k in v}
    rows = lambda keys: "".join("| %s | %s | %s |\n" % (p, k, show(ALL[p, k][0], k, ALL[p, k][1])) for p, k in sorted(keys))
    with open(os.path.join(here, "SETTINGS.md"), "w") as f:
        f.write("# Every setting Clean look changes\n\nMade by tools/make_cfg.py. Colours are #RRGGBBAA. Nothing else is changed: "
                "not the navigation style, units, shortcuts, recent files or window size.\n\n## Layout (%d)\n\n| Group | Setting | Value |\n|---|---|---|\n" % len(mine)
                + rows(mine) + "\n## Colours, the same as FreeCAD's own theme FreeCAD Dark (%d)\n\n| Group | Setting | Value |\n|---|---|---|\n" % (len(ALL) - len(mine))
                + rows(set(ALL) - mine))
