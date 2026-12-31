#!/usr/bin/env python3
# SPDX-License-Identifier: LGPL-2.1-or-later
"""Writes "Clean look/Clean look.cfg". Every setting of the pack is in the table below."""
import os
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


def tree(settings):
    top = X.Element("FCParameters")
    root = X.SubElement(top, "FCParamGroup", Name="Root")
    for path, values in settings.items():
        g = root
        for n in path.split("/"):
            found = [x for x in g if x.tag == "FCParamGroup" and x.get("Name") == n]
            g = found[0] if found else X.SubElement(g, "FCParamGroup", Name=n)
        for k, v in values.items():
            if isinstance(v, bool):
                X.SubElement(g, "FCBool", Name=k, Value=str(int(v)))
            elif isinstance(v, int):
                X.SubElement(g, "FCUInt" if "Color" in k or k == "ItemBackground" else "FCInt", Name=k, Value=str(v))
            else:
                X.SubElement(g, "FCText", Name=k).text = v
    X.indent(top)
    return top


if __name__ == "__main__":
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(here, "Clean look", "Clean look.cfg"), "wb") as f:
        f.write(b'<?xml version="1.0" encoding="UTF-8" standalone="no" ?>\n' + X.tostring(tree(SETTINGS), encoding="UTF-8", xml_declaration=False) + b"\n")
    print(sum(len(v) for v in SETTINGS.values()), "settings")
