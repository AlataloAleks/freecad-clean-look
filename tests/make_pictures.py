# SPDX-License-Identifier: LGPL-2.1-or-later
"""Pictures of every situation; LOOK_ARG is the start of the file names (before, after)."""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from look_helper import *  # noqa


def pictures():
    n = ARG or "x"
    picture(n + "_1_empty.png", 1.5)
    d = bracket()
    wb("PartDesignWorkbench")
    picture(n + "_2_partdesign.png")
    log("\n".join(docks() + bars()))
    Gui.Selection.addSelection(d.Name, "Body", "Pad.")
    picture(n + "_3_selected.png")
    Gui.Selection.clearSelection()
    Gui.activeDocument().setEdit("Pad")
    picture(n + "_4_task.png", 1.2)
    log("\n".join(docks()))
    Gui.activeDocument().resetEdit()
    pump(0.5)
    Gui.activeDocument().setEdit("Sketch")
    picture(n + "_5_sketcher.png", 1.5)
    log("\n".join(bars()))
    Gui.activeDocument().resetEdit()
    pump(0.5)
    view().viewIsometric()
    view().fitAll()
    for w, f in (("PartWorkbench", "6_part"), ("AssemblyWorkbench", "7_assembly")):
        wb(w)
        picture(n + "_" + f + ".png")
        log(w, "\n".join(bars()))


run(pictures)
