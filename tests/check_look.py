# SPDX-License-Identifier: LGPL-2.1-or-later
"""Is the look there? LOOK_ARG: normal (quit normally), wait (stay open until killed)."""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from look_helper import *  # noqa


def rows():
    """y positions of the toolbars below the menu bar"""
    return sorted({t.geometry().y() for t in mw().findChildren(QtWidgets.QToolBar) if t.isVisible() and t.parent() is mw()
                   and mw().toolBarArea(t) == QtCore.Qt.TopToolBarArea and not t.isFloating()})


def cut():
    out = []
    for t in mw().findChildren(QtWidgets.QToolBar):
        e = t.findChild(QtWidgets.QToolButton, "qt_toolbar_ext_button")
        if t.isVisible() and e and e.isVisible():
            out.append(t.objectName())
    return out


def f():
    d = bracket()
    check(par("Preferences/MainWindow").GetString("Theme") == "Clean look", "theme")
    tab = next((w for w in mw().findChildren(QtWidgets.QWidget) if w.metaObject().className() == "Gui::WorkbenchTabWidget"), None)
    check(tab is not None and tab.isVisible() and mw().menuBar().isAncestorOf(tab), "workbench tabs in the menu bar")
    for w in ("PartDesignWorkbench", "AssemblyWorkbench", "PartWorkbench", "CAMWorkbench", "TechDrawWorkbench", "DraftWorkbench", "SpreadsheetWorkbench"):
        wb(w)
        pump(0.4)
        r = rows()
        check(len(r) <= 1, "%s: %d row(s) of tools, >> on %s, 3D view starts at %d" % (w, len(r), cut(), mw().centralWidget().y()))
    wb("PartDesignWorkbench")
    bar, menu = tab.findChild(QtWidgets.QTabBar), mw().menuBar()
    more = menu.findChild(QtWidgets.QToolButton, "qt_menubar_ext_button")
    log("tabs: %d wide, need %d; menu >> : %s; window %d x %d" % (bar.width(), bar.sizeHint().width(), more.isVisible(), mw().width(), mw().height()))
    Gui.activeDocument().setEdit("Sketch")
    pump(0.8)
    check(len(rows()) <= 1, "Sketcher: %d row(s), >> on %s" % (len(rows()), cut()))
    for n, side in (("Model", "OverlayLeft"), ("Tasks", "OverlayRight")):
        k = mw().findChild(QtWidgets.QDockWidget, n)
        t = next(t for t in mw().findChildren(QtWidgets.QTabWidget) if t.objectName() == side)
        check(t.isAncestorOf(k) and k.isVisible(), "%s floats %s" % (n, side))
    picture("check.png")
    Gui.activeDocument().resetEdit()
    pump(0.3)
    if ARG == "wait":
        log("ready to be killed")
        pump(60)


run(f, "normal")
