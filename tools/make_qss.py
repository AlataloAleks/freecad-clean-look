#!/usr/bin/env python3
# SPDX-License-Identifier: LGPL-2.1-or-later
"""FreeCAD can load one main stylesheet and that cannot include another. So: a copy of FreeCAD's
own FreeCAD.qss plus additions.qss. Run again after a FreeCAD update."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
src = sys.argv[1] if len(sys.argv) > 1 else "/usr/share/freecad/Gui/Stylesheets/FreeCAD.qss"
out = os.path.join(os.path.dirname(HERE), "Clean look", "Clean look.qss")
with open(out, "w") as f:
    f.write(open(src).read().rstrip() + "\n" + open(os.path.join(HERE, "additions.qss")).read())
print(out)
