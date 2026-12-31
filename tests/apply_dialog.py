# SPDX-License-Identifier: LGPL-2.1-or-later
"""As a person does it, in Edit > Preferences > General. LOOK_ARG: on (theme Clean look, OK), ok (only OK),
off (Apply of the pack Clean look off, OK). Then quits normally."""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from look_helper import *  # noqa


def boxes():
    for x in QtWidgets.QApplication.topLevelWidgets():
        if isinstance(x, QtWidgets.QMessageBox) and x.isVisible():
            log("message:", x.text(), [b.text() for b in x.buttons()])
            (next((b for b in x.buttons() if "ater" in b.text() or "No" in b.text()), None) or x.buttons()[-1]).click()


def in_dialog():
    w = QtWidgets.QApplication.activeModalWidget()
    try:
        log("dialog", w.metaObject().className())
        themes = w.findChild(QtWidgets.QComboBox, "themesCombobox")
        log("themes", [themes.itemText(i) for i in range(themes.count())], "now:", themes.currentText())
        if ARG == "on":
            themes.setCurrentText("Clean look")
            themes.activated.emit(themes.currentIndex())
        if ARG == "off":
            t = next(t for t in w.findChildren(QtWidgets.QTableWidget) if t.objectName() == "PreferencePacks")
            names = [t.item(r, 0).text() for r in range(t.rowCount())]
            log("packs", names)
            r = names.index("Clean look off")
            next(t.cellWidget(r, c) for c in range(t.columnCount()) if isinstance(t.cellWidget(r, c), QtWidgets.QPushButton)).click()
            pump(1)
            log("after Apply: theme", par("Preferences/MainWindow").GetString("Theme"), "box", [b.currentText() for x in QtWidgets.QApplication.topLevelWidgets() for b in x.findChildren(QtWidgets.QComboBox, "themesCombobox")])
    except Exception:
        check(False, traceback.format_exc())
    finally:
        ok = next(b for b in w.findChildren(QtWidgets.QPushButton) if b.text().replace("&", "") == "OK")
        QtCore.QTimer.singleShot(800, boxes)
        ok.click()


def f():
    QtCore.QTimer.singleShot(2000, in_dialog)
    Gui.runCommand("Std_DlgPreferences")
    pump(1)
    picture("applied_live.png")
    now = par("Preferences/MainWindow").GetString("Theme")
    check((now == "Clean look") == (ARG != "off"), "the theme is now " + now)
    log("\n".join(bars() + docks()))


run(f, "normal")
