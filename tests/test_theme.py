# SPDX-License-Identifier: LGPL-2.1-or-later
"""The points that are open in OpenTheme: fields in the 3D view while sketching (Qt 6.12), header of the floating
panels, active workbench tab, constraint list; the colours of the solver messages; dialogs and menus."""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from look_helper import *  # noqa


def light(c):
    v = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in (c.redF(), c.greenF(), c.blueF())]
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]


def contrast(image):
    """Between the most common colour and the one that differs most from it"""
    count = {}
    for x in range(image.width()):
        for y in range(image.height()):
            p = image.pixel(x, y)
            count[p] = count.get(p, 0) + 1
    back = light(QtGui.QColor(max(count, key=count.get)))
    return max((max(back, light(QtGui.QColor(p))) + 0.05) / (min(back, light(QtGui.QColor(p))) + 0.05) for p, n in count.items() if n > 3)


def dialog():
    w = QtWidgets.QApplication.activeModalWidget()
    pump(0.5)
    w.grab().save(os.path.join(OUT, "theme_5_preferences.png"))
    w.reject()


def f():
    d = bracket()
    wb("PartDesignWorkbench")
    missing = [n for n in ("Clean look/cleanlook_images/check_ondark.svg",) if not os.path.exists(os.path.join(ADDON, n))]
    check(not missing and QtCore.QFile.exists("qss:cleanlook_images/check_ondark.svg"), "our images are found under their own name")
    bar = next(b for b in mw().findChildren(QtWidgets.QTabBar) if b.parent().metaObject().className() == "Gui::WorkbenchTabWidget" and b.isVisible())
    picture_of = bar.grab().toImage()
    for i in (bar.currentIndex(), (bar.currentIndex() + 1) % bar.count()):
        c = contrast(picture_of.copy(bar.tabRect(i).adjusted(24, 2, -2, -4)))
        check(c > 4.5, "workbench tab %s: contrast %.1f" % (bar.tabText(i), c))
    Gui.activeDocument().setEdit("Sketch")
    pump(1)
    task = mw().findChild(QtWidgets.QDockWidget, "Tasks")
    bars = [w for w in mw().findChildren(QtWidgets.QWidget) if w.metaObject().className() == "Gui::OverlayTitleBar" and w.isVisible() and w.height() > 3]
    check(len(bars) <= 2, "headers of the floating panels: %s" % [w.geometry().getRect() for w in bars])
    for w in task.findChildren(QtWidgets.QListWidget):
        if w.isVisible() and w.count():
            r = w.visualItemRect(w.item(0))
            c = contrast(w.viewport().grab(r.adjusted(60, 1, -20, -1)).toImage())
            check(c > 4.5, "%s: contrast %.1f, row %d px" % (w.metaObject().className(), c, r.height()))
    label = next(w for w in task.findChildren(QtWidgets.QLabel) if w.metaObject().className() == "Gui::StatefulLabel")
    was = label.property("state")
    for state in ("fully_constrained", "conflicting_constraints", "redundant_constraints", "solver_failed"):
        label.setProperty("state", state)
        label.style().unpolish(label)
        label.style().polish(label)
        pump(0.1)
        log("  ", state, label.palette().color(label.foregroundRole()).name())
        check(label.palette().color(label.foregroundRole()).name() != "#cbced2", "the solver message has a colour of its own: " + state)
    label.setProperty("state", was)
    Gui.runCommand("Sketcher_CreateRectangle")
    pump(0.4)
    x, y = middle(view().graphicsView().viewport())
    mouse_to(x - 150, y - 60)
    pump(0.3)
    mouse_to(x - 140, y - 50)
    pump(0.5)
    fields = lambda: [w for w in view().graphicsView().findChildren(QtWidgets.QAbstractSpinBox) + QtWidgets.QApplication.allWidgets()
                      if isinstance(w, QtWidgets.QAbstractSpinBox) and w.isVisible() and not task.isAncestorOf(w)]
    picture("theme_1_onview_start.png")
    click((x - 140, y - 50))
    mouse_to(x + 60, y + 70)
    pump(0.3)
    mouse_to(x + 70, y + 80)
    pump(0.5)
    for w in dict.fromkeys(fields()):
        e = w.findChild(QtWidgets.QLineEdit)
        need = e.fontMetrics().horizontalAdvance(e.text())
        check(e.width() >= need and e.height() >= e.fontMetrics().height() - 2, "field in the view %r: %d x %d, the text needs %d" % (e.text(), e.width(), e.height(), need))
    check(fields(), "there are fields in the view while drawing")
    picture("theme_2_onview_size.png")
    for kind in (QtCore.QEvent.KeyPress, QtCore.QEvent.KeyRelease):  # end the tool as a person does
        QtWidgets.QApplication.postEvent(QtWidgets.QApplication.focusWidget(), QtGui.QKeyEvent(kind, QtCore.Qt.Key_Escape, QtCore.Qt.NoModifier))
    pump(0.5)
    Gui.activeDocument().resetEdit()
    pump(0.6)
    check(not fields(), "no field is left in the view after the sketch")
    Gui.activeDocument().setEdit("Pad")
    pump(1)
    area = next(a for a in task.findChildren(QtWidgets.QScrollArea) if a.isVisible())
    check(not area.verticalScrollBar().isVisible(), "the Pad task fits without a scroll bar: %d px too long" % area.verticalScrollBar().maximum())
    Gui.activeDocument().resetEdit()
    pump(0.5)
    menu = next(a.menu() for a in mw().menuBar().actions() if a.text().replace("&", "") == "View")
    menu.popup(QtCore.QPoint(560, 32))
    pump(0.6)
    menu.grab().save(os.path.join(OUT, "theme_4_menu.png"))
    menu.close()
    QtCore.QTimer.singleShot(1500, dialog)
    Gui.runCommand("Std_DlgPreferences")
    pump(0.3)


run(f)
