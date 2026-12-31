#!/usr/bin/env python3
# SPDX-License-Identifier: LGPL-2.1-or-later
"""compare_settings.py <before.cfg> <after.cfg>: every setting from before that is different or gone,
and every new one in the layout groups. Not: recent files, last folder. FreeCAD itself writes about
400 default values into the settings the first time its preferences are closed with OK; those are only counted."""
import sys
import xml.etree.ElementTree as X


def read(f):
    out = {}

    def walk(e, p):
        for x in e:
            q = p + "/" + (x.get("Name") or "")
            if x.tag == "FCParamGroup":
                walk(x, q)
            elif not any(k in q for k in ("RecentFiles", "FileOpenSavePath", "LastModule", "/History/")):
                out[q] = x.get("Value") or x.text or ""
    walk(X.parse(f).getroot(), "")
    return out


a, b = read(sys.argv[1]), read(sys.argv[2])
LAYOUT = ("BaseApp/MainWindow", "TreeView/", "Workbenches/", "PersistentToolbars", "Preferences/MainWindow")
diff = [k for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k) and (k in a or any(x in k for x in LAYOUT))]
for k in diff:
    print("  %s: %s -> %s" % (k.replace("/Root/", ""), str(a.get(k))[:60], str(b.get(k))[:60]))
print("%d settings before, %d differ, %d new outside the layout" % (len(a), len(diff), len(set(b) - set(a) - set(diff))))
