# SPDX-License-Identifier: LGPL-2.1-or-later
"""How fast does a model of many parts turn? Run once without the look and once with it."""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from look_helper import *  # noqa
import Part
from pivy import coin

N = 1200


def turn(label, frames=60):
    v = view()
    vp = v.graphicsView().viewport()
    cam = v.getCameraNode()
    step = coin.SbRotation(coin.SbVec3f(0, 0, 1), 0.05)
    times = []
    for i in range(frames):
        t = time.perf_counter()
        cam.orientation.setValue(cam.orientation.getValue() * step)
        vp.repaint()
        QtWidgets.QApplication.processEvents()
        times.append((time.perf_counter() - t) * 1000)
    times.sort()
    log("%-34s middle %.1f ms (%.0f per second), slowest tenth from %.1f ms, 3D view %d x %d"
        % (label, times[len(times) // 2], 1000 / times[len(times) // 2], times[int(len(times) * 0.9)], vp.width(), vp.height()))


def f():
    d = App.newDocument("Many")
    s = Part.makeBox(8, 8, 8).cut(Part.makeCylinder(2.5, 20, App.Vector(4, 4, -5)))
    for i in range(N):
        o = d.addObject("Part::Feature", "P%d" % i)
        o.Shape = s
        o.Placement.Base = App.Vector(12 * (i % 20), 12 * (i // 20 % 10), 12 * (i // 200))
    d.recompute()
    view().viewIsometric()
    view().fitAll()
    pump(1)
    for n in (1, 2):
        turn("nothing selected (%d)" % n)
    Gui.Selection.addSelection(d.Name, "P5")
    pump(0.6)
    turn("a part selected")
    Gui.runCommand("Std_TransformManip")
    pump(1)
    turn("with the task Transform open")
    picture("speed.png")


run(f)
