#!/usr/bin/env python3
# SPDX-License-Identifier: LGPL-2.1-or-later
"""pack_in_settings.py <user.cfg>: which values of the pack are not in the settings?"""
import os
import sys
import xml.etree.ElementTree as X


def read(f):
    out = {}

    def walk(e, p):
        for x in e:
            q = p + "/" + (x.get("Name") or "")
            if x.tag == "FCParamGroup":
                walk(x, q)
            else:
                out[q] = x.get("Value") or x.text or ""
    walk(X.parse(f).getroot(), "")
    return out


pack = read(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Clean look", "Clean look.cfg"))
now = read(sys.argv[1])
off = [(k, v, now.get(k)) for k, v in pack.items() if now.get(k) != v]
for x in off:
    print("  %s: pack %s, settings %s" % x)
print(len(pack), "values,", len(off), "different")
