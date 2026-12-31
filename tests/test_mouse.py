# SPDX-License-Identifier: LGPL-2.1-or-later
"""Real mouse events: the empty parts of the floating panels must let the mouse through to the
model, the names in the tree must not. Pictures over a light, busy model."""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from look_helper import *  # noqa
import Part
from pivy import coin  # noqa: F401  (the camera node needs it)


def test():
    d = bracket()
    wb("PartDesignWorkbench")
    V = App.Vector
    o = d.addObject("Part::Feature", "Blocks")
    o.Shape = Part.makeCompound([Part.makeBox(6, 6, 6, V(10 * i, 10 * j, 0)) for i in range(40) for j in range(26)])
    o.ViewObject.ShapeColor = (0.95, 0.95, 0.92)
    d.Body.ViewObject.Visibility = False
    d.recompute()
    v = view()
    v.viewTop()
    v.fitAll()
    pump(0.3)
    cam = v.getCameraNode()
    cam.height.setValue(cam.height.getValue() * 0.4)
    pump(0.5)
    Gui.Selection.clearSelection()
    picture("mouse_1_busy.png")
    left = next(t for t in mw().findChildren(QtWidgets.QTabWidget) if t.objectName() == "OverlayLeft")
    x0, y0 = left.mapToGlobal(QtCore.QPoint(0, 0)).toTuple()
    tw = [t for t in left.findChildren(QtWidgets.QTreeWidget) if t.isVisible()][0]
    # a click on the empty part of the tree panel selects the model below it
    hits = 0
    for dy in (260, 285, 310, 335):
        for dx in (150, 163, 176):
            Gui.Selection.clearSelection()
            click((x0 + dx, y0 + dy))
            pump(0.15)
            hits += any(s.ObjectName == "Blocks" for s in Gui.Selection.getSelectionEx())
    check(hits >= 3, "clicks in the empty part of the tree panel reach the model: %d of 12 hit a block" % hits)
    row = tw.visualItemRect(tw.topLevelItem(0)).height()
    check(row <= 24, "the rows of the tree are slim: %d px" % row)
    # a click on a name selects that object
    tw.expandAll()
    pump(0.4)
    names = ["Pad", "Sketch", "Fillet", "Blocks", "Pad001", "Sketch001", "Pad"]
    bad = []
    for n in names:
        r = tw.visualItemRect(tw.findItems(n, QtCore.Qt.MatchExactly | QtCore.Qt.MatchRecursive)[0])
        for x in (28, 45):  # the icon, the text
            Gui.Selection.clearSelection()
            pump(0.15)
            p = tw.viewport().mapToGlobal(QtCore.QPoint(r.x() + x, r.center().y()))
            click((p.x(), p.y()))
            pump(0.3)
            sel = [(s.ObjectName, s.SubElementNames) for s in Gui.Selection.getSelectionEx("", 0)]
            if not any(n + "." in str(s) or n == s[0] for s in sel):
                bad.append((n, x, (p.x(), p.y()), sel))
    check(not bad, "every click on a name in the tree selects it; not so: %s" % bad)
    picture("mouse_2_selected.png")
    Gui.Selection.clearSelection()
    # wheel over the empty part zooms the view
    h = cam.height.getValue()
    mouse_to(x0 + 280, y0 + 330)
    pump(0.2)
    button(4, 1), button(4, 0)
    pump(0.6)
    check(abs(v.getCameraNode().height.getValue() - h) > 1e-3, "the wheel over the empty part of the panel zooms the view")
    # task open: panel shows, closing hides it
    Gui.activeDocument().setEdit("Sketch")
    pump(1)
    right = next(t for t in mw().findChildren(QtWidgets.QTabWidget) if t.objectName() == "OverlayRight")
    check(right.isVisible(), "the task panel shows with a task")
    picture("mouse_3_task.png")
    Gui.activeDocument().resetEdit()
    pump(0.6)
    task = mw().findChild(QtWidgets.QDockWidget, "Tasks")
    shown = [w for w in task.findChildren(QtWidgets.QWidget) if w.isVisible() and w.inherits('QSint::ActionGroup')]
    # FreeCAD's own suggestions (1 or 2 small groups) may stay; with ShowTaskWatcher off it shows all 16 at once
    check(len(shown) <= 2, "after the task only FreeCAD's suggestions are left: %d group(s)" % len(shown))
    picture("mouse_4_after.png")


run(test)
