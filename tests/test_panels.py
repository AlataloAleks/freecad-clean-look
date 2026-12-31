# SPDX-License-Identifier: LGPL-2.1-or-later
"""Every panel and toolbar can be switched on; what the look does over a spreadsheet and a drawing page."""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from look_helper import *  # noqa


def f():
    d = bracket()
    for x in mw().findChildren(QtWidgets.QDockWidget):
        if x.objectName() in ("Report view", "Python console", "Selection view"):
            x.toggleViewAction().trigger()
            pump(0.5)
            check(x.isVisible() and x.height() > 60, "%s opens: %s in %s" % (x.objectName(), x.geometry().getRect(), type(x.parent()).__name__))
    picture("panels_1_open.png", 0.3)
    for x in mw().findChildren(QtWidgets.QDockWidget):
        if x.objectName() in ("Report view", "Python console", "Selection view"):
            x.toggleViewAction().trigger()
    pump(0.4)
    left = next(t for t in mw().findChildren(QtWidgets.QTabWidget) if t.objectName() == "OverlayLeft")
    model = mw().findChild(QtWidgets.QDockWidget, "Model")
    # View > Panels > Model does nothing while the panel floats (FreeCAD itself, see README): Ctrl+Left does it
    Gui.runCommand("Std_DockOverlayToggleLeft")
    pump(0.7)
    check(not model.isVisible(), "Toggle Left (Ctrl+Left) hides the tree")
    Gui.runCommand("Std_DockOverlayToggleLeft")
    pump(0.7)
    check(model.isVisible() and left.isAncestorOf(model), "and shows it again, floating")
    for n in ("Structure", "Help", "Macro"):
        t = mw().findChild(QtWidgets.QToolBar, n)
        t.toggleViewAction().trigger()
        pump(0.3)
        check(t.isVisible(), "toolbar %s can be switched on: %s" % (n, t.geometry().getRect()))
        t.toggleViewAction().trigger()
    s = d.addObject("Spreadsheet::Sheet", "Sheet")
    s.set("A1", "Length")
    s.set("B1", "80")
    d.recompute()
    s.ViewObject.doubleClicked()
    pump(1.2)
    log("spreadsheet: tree over it:", left.isVisible() and left.width(), left.geometry().getRect())
    picture("panels_2_spreadsheet.png", 0.3)
    Gui.runCommand("Std_DockOverlayToggleLeft")
    pump(0.7)
    check(model.isVisible(), "Ctrl+Left shows the tree over a spreadsheet")
    p = d.addObject("TechDraw::DrawPage", "Page")
    t = d.addObject("TechDraw::DrawSVGTemplate", "Template")
    import glob
    t.Template = sorted(glob.glob(App.getResourceDir() + "Mod/TechDraw/Templates/**/A4*andscape*.svg", recursive=True))[0]
    p.Template = t
    d.recompute()
    p.ViewObject.doubleClicked()
    pump(1.5)
    log("drawing: tree over it:", left.isVisible() and left.width())
    picture("panels_3_drawing.png", 0.3)


run(f)
