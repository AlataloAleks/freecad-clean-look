#!/usr/bin/env python3
# SPDX-License-Identifier: LGPL-2.1-or-later
"""Clean look for a FreeCAD that is closed.

  clean_look.py on    <user.cfg>            saves a copy next to it, then puts the look into the settings
  clean_look.py back  <user.cfg> [<copy>]   puts back the settings from the (newest) copy

user.cfg is FreeCAD's settings file, for example ~/.config/FreeCAD/v26-3/user.cfg"""
import glob
import os
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as X

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOD = os.path.dirname(HERE)  # the folder Mod, when this runs from the installed add-on
PACK = os.path.join(HERE, "Clean look", "Clean look.cfg")


def merge(new, old):
    for n in new:
        o = next((x for x in old if x.get("Name") == n.get("Name") and (x.tag == n.tag or "FCParamGroup" not in (x.tag, n.tag))), None)
        if n.tag == "FCParamGroup":
            if o is None:
                o = X.SubElement(old, "FCParamGroup", Name=n.get("Name"))
            merge(n, o)
        else:
            if o is not None:
                old.remove(o)
            old.append(n)


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ("on", "back"):
        sys.exit(__doc__)
    cfg = os.path.realpath(sys.argv[2])
    if subprocess.run(["pgrep", "-x", "freecad|FreeCAD"], capture_output=True).returncode == 0:
        sys.exit("FreeCAD is open and would write over the settings when it closes: close it first")
    if sys.argv[1] == "on":
        copy = cfg + time.strftime(".before-clean-look-%Y%m%d-%H%M%S")
        shutil.copy2(cfg, copy)
        t = X.parse(cfg)
        style = t.getroot().find('.//FCParamGroup[@Name="Preferences"]/FCParamGroup[@Name="MainWindow"]/FCText[@Name="StyleSheet"]')
        if os.path.basename(MOD) == "Mod" and (style is None or style.text != "Clean look.qss"):  # for "Clean look off" inside FreeCAD
            os.makedirs(os.path.join(os.path.dirname(MOD), "CleanLook"), exist_ok=True)
            shutil.copy2(cfg, os.path.join(os.path.dirname(MOD), "CleanLook", "before.cfg"))
        merge(X.parse(PACK).getroot(), t.getroot())
        t.write(cfg + ".new", encoding="UTF-8", xml_declaration=True)
        os.replace(cfg + ".new", cfg)
        print("the look is in", cfg, "\nthe settings from before are in", copy)
    else:
        copies = sorted(glob.glob(glob.escape(cfg) + ".before-clean-look-*"))
        copy = sys.argv[3] if len(sys.argv) > 3 else copies[-1] if copies else sys.exit("no copy found next to " + cfg)
        shutil.copy2(copy, cfg)
        print("back to", copy)


main()
