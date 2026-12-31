# SPDX-License-Identifier: LGPL-2.1-or-later
"""With the add-on Try out (LOOK_MODS): into its workbench and out again, the look must be the same."""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from look_helper import *  # noqa


def state():
    out = {}
    for t in mw().findChildren(QtWidgets.QToolBar):
        out["bar " + t.objectName()] = (t.isVisible(), t.geometry().getRect() if t.isVisible() else None, type(t.parent()).__name__)
    for d in mw().findChildren(QtWidgets.QDockWidget):
        if d.windowTitle() != "Try out":
            out["dock " + d.objectName()] = (d.isVisible(), type(d.parent()).__name__)
    for t in mw().findChildren(QtWidgets.QTabWidget):
        if t.metaObject().className() == "Gui::OverlayTabWidget":
            out["overlay " + t.objectName()] = (t.isVisible(), t.geometry().getRect() if t.isVisible() else None, [t.tabText(i) for i in range(t.count())])
    return out


def f():
    bracket()
    wb("PartDesignWorkbench")
    pump(0.5)
    tabs = next(w for w in mw().findChildren(QtWidgets.QWidget) if w.metaObject().className() == "Gui::WorkbenchTabWidget").findChild(QtWidgets.QTabBar)
    names = [tabs.tabText(i) for i in range(tabs.count())]
    check("Try out" in names, "Try out is one of the tabs: %s, all fit: %s" % (names, tabs.sizeHint().width() <= tabs.width()))
    for b in mw().findChildren(QtWidgets.QToolButton):
        if b.isVisible() and "ry out" in (b.toolTip() + b.text()):
            log("button:", b.toolTip()[:60].replace("\n", " "), b.mapTo(mw(), QtCore.QPoint(0, 0)).toTuple(), type(b.parent()).__name__, b.parent().objectName())
    picture("tryout_1_before.png", 0.3)
    a = state()
    for n in range(2):
        if n == 0:  # by the tab, with the mouse
            i = names.index("Try out")
            p = tabs.mapToGlobal(tabs.tabRect(i).center())
            click((p.x(), p.y()))
        else:
            Gui.activateWorkbench("TryOutWorkbench")
        pump(1.5)
        check(Gui.activeWorkbench().__class__.__name__ == "TryOutWorkbench", "in the workbench")
        d = next((d for d in mw().findChildren(QtWidgets.QDockWidget) if d.windowTitle() == "Try out" and d.isVisible()), None)
        check(d is not None and d.isVisible() and d.width() > 150, "its panel shows: %s" % (d and (d.geometry().getRect(), type(d.parent()).__name__),))
        log("toolbars on:", [t.objectName() for t in mw().findChildren(QtWidgets.QToolBar) if t.isVisible()])
        picture("tryout_2_in_%d.png" % n, 0.3)
        wb("PartDesignWorkbench")
        pump(1.2)
        b = state()
        diff = ["%s: %s -> %s" % (k, a.get(k), b.get(k)) for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)]
        check(not diff, "back in Part Design all is as before: %s" % diff)
    picture("tryout_3_after.png", 0.3)


run(f, "normal")
