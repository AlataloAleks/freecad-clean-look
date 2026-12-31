# SPDX-License-Identifier: LGPL-2.1-or-later
"""For scripts inside hidden_freecad.sh: log, pictures, mouse, a simple test part, applying the pack."""
import ctypes as C
import faulthandler
import os
import time
import traceback

import FreeCAD as App
import FreeCADGui as Gui
from PySide import QtCore, QtGui, QtWidgets

ADDON, OUT, ARG = os.environ["LOOK_ADDON"], os.environ["LOOK_OUT"], os.environ.get("LOOK_ARG", "")
log_file = open(os.path.join(OUT, "log.txt"), "w")
results = []
faulthandler.enable(log_file)
faulthandler.dump_traceback_later(110, exit=True, file=log_file)


def log(*a):
    print(*a, file=log_file, flush=True)


def check(ok, text):
    results.append((bool(ok), text))
    log("ok  " if ok else "FAIL", text)
    return ok


def pump(seconds=0.05):
    end = time.time() + seconds
    while True:
        QtWidgets.QApplication.processEvents()
        if time.time() >= end:
            return
        time.sleep(0.002)


_x, _t = C.CDLL("libX11.so.6"), C.CDLL("libXtst.so.6")
_x.XOpenDisplay.restype = C.c_void_p
_d = C.c_void_p(_x.XOpenDisplay(None))


def _send(f, *a):
    f(_d, *a, C.c_ulong(0))
    _x.XFlush(_d)


def mouse_to(x, y):
    _send(_t.XTestFakeMotionEvent, -1, int(x), int(y))


def button(n, down):
    _send(_t.XTestFakeButtonEvent, n, int(down))


def click(p, n=1):
    mouse_to(*p)
    pump(0.08)
    button(n, 1)
    pump(0.03)
    button(n, 0)
    pump(0.15)


def middle(w):
    p = w.mapToGlobal(w.rect().center())
    return p.x(), p.y()


def mw():
    return Gui.getMainWindow()


def view():
    return Gui.activeDocument().activeView()


def picture(name, wait=0.6):
    pump(wait)
    mw().grab().save(os.path.join(OUT, name))
    log("picture", name)


def par(path):
    return App.ParamGet("User parameter:BaseApp/" + path)


def docks():
    out = []
    for d in mw().findChildren(QtWidgets.QDockWidget):
        out.append("%-16s visible=%s parent=%s geo=%s" % (d.objectName(), d.isVisible(), type(d.parent()).__name__, d.geometry().getRect()))
    for t in mw().findChildren(QtWidgets.QTabWidget):
        if t.metaObject().className() == "Gui::OverlayTabWidget":
            out.append("overlay %s visible=%s geo=%s tabs=%s" % (t.objectName(), t.isVisible(), t.geometry().getRect(), [t.tabText(i) for i in range(t.count())]))
    return out


def bars():
    out = []
    for t in mw().findChildren(QtWidgets.QToolBar):
        if t.isVisible():
            p = t.mapTo(mw(), QtCore.QPoint(0, 0))
            ext = t.findChild(QtWidgets.QToolButton, "qt_toolbar_ext_button")
            out.append("%-34s x=%d y=%d w=%d h=%d >>%s parent=%s" % (t.objectName(), p.x(), p.y(), t.width(), t.height(), bool(ext and ext.isVisible()), type(t.parent()).__name__))
    return out


def bracket(name="Bracket", save=False):
    """A simple angle bracket made for these pictures: body with sketches, pads, pocket, fillet."""
    import Part
    import Sketcher
    V = App.Vector
    d = App.newDocument(name)
    b = d.addObject("PartDesign::Body", "Body")
    b.Label = "Bracket"

    def rect(s, x0, y0, x1, y1):
        p = [V(x0, y0, 0), V(x1, y0, 0), V(x1, y1, 0), V(x0, y1, 0)]
        n = s.GeometryCount
        s.addGeometry([Part.LineSegment(p[i], p[(i + 1) % 4]) for i in range(4)], False)
        s.addConstraint([Sketcher.Constraint("Coincident", n + i, 2, n + (i + 1) % 4, 1) for i in range(4)]
                        + [Sketcher.Constraint("Horizontal", n), Sketcher.Constraint("Horizontal", n + 2),
                           Sketcher.Constraint("Vertical", n + 1), Sketcher.Constraint("Vertical", n + 3)])
        return n
    s = b.newObject("Sketcher::SketchObject", "Sketch")
    s.AttachmentSupport = (b.Origin.OriginFeatures[3], [""])
    s.MapMode = "FlatFace"
    rect(s, -40, -25, 40, 25)
    s.addConstraint([Sketcher.Constraint("DistanceX", 0, 1, 0, 2, 80), Sketcher.Constraint("DistanceY", 1, 1, 1, 2, 50),
                     Sketcher.Constraint("Symmetric", 0, 1, 1, 2, -1, 1)])
    for x in (-28, 28):
        c = s.addGeometry(Part.Circle(V(x, -12, 0), V(0, 0, 1), 3.5), False)
        s.addConstraint([Sketcher.Constraint("Radius", c, 3.5), Sketcher.Constraint("DistanceX", -1, 1, c, 3, x) if x > 0 else Sketcher.Constraint("DistanceX", c, 3, -1, 1, -x),
                         Sketcher.Constraint("DistanceY", c, 3, -1, 1, 12)])
    p = b.newObject("PartDesign::Pad", "Pad")
    p.Profile = s
    p.Length = 8
    d.recompute()
    s2 = b.newObject("Sketcher::SketchObject", "Sketch001")
    s2.AttachmentSupport = (b.Origin.OriginFeatures[4], [""])
    s2.MapMode = "FlatFace"
    rect(s2, -40, 0, 40, 45)
    c = s2.addGeometry(Part.Circle(V(0, 28, 0), V(0, 0, 1), 9), False)
    s2.addConstraint([Sketcher.Constraint("Radius", c, 9), Sketcher.Constraint("PointOnObject", c, 3, -2)])
    s2.AttachmentOffset.Base = V(0, 0, -25)
    p2 = b.newObject("PartDesign::Pad", "Pad001")
    p2.Profile = s2
    p2.Length = 8
    d.recompute()
    f = b.newObject("PartDesign::Fillet", "Fillet")
    e = [i + 1 for i, x in enumerate(p2.Shape.Edges) if len(x.Vertexes) == 2 and abs(x.Vertexes[0].Z - 45) < 1e-6 and abs(x.Vertexes[1].Z - 45) < 1e-6
         and abs(abs(x.Vertexes[0].X) - 40) < 1e-6 and abs(x.Vertexes[0].X - x.Vertexes[1].X) < 1e-6]
    f.Base = (p2, ["Edge%d" % i for i in e])
    f.Radius = 10
    d.recompute()
    for x in (s, s2, p, p2):
        x.ViewObject.Visibility = False
    if save:
        d.saveAs(os.path.join(OUT, name + ".FCStd"))
    Gui.getDocument(d.Name).Modified = False
    v = view()
    v.viewIsometric()
    v.fitAll()
    pump(0.5)
    return d


def wb(name):
    Gui.activateWorkbench(name)
    pump(0.6)


def run(f, quit=True):
    def go():
        t0 = time.time()
        try:
            mw().showMaximized()
            pump(1.0)
            f()
        except Exception:
            check(False, "stopped:\n" + traceback.format_exc())
        finally:
            rv = mw().findChild(QtWidgets.QTextEdit, "Report view")
            txt = rv.toPlainText().strip() if rv else ""
            if txt:
                log("REPORT VIEW:\n" + txt[-2500:])
            log("%d checks, %d failed, %.0f s" % (len(results), sum(1 for ok, _ in results if not ok), time.time() - t0))
            if quit == "normal":
                for d in list(App.listDocuments()):
                    App.closeDocument(d)
                mw().close()
            elif quit:
                os._exit(0)
    QtCore.QTimer.singleShot(1500, go)
