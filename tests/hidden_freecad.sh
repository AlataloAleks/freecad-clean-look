#!/bin/sh
# SPDX-License-Identifier: LGPL-2.1-or-later
# Run a script in a FreeCAD that nobody sees and that shares nothing with yours:
#   hidden_freecad.sh <script.py> [seconds]
# Own home folder, own D-Bus, own virtual screen. Only one FreeCAD runs at a time.
#   LOOK_WORK    work folder (default: a new temp folder); its home/user.cfg are the settings
#   LOOK_SIZE    screen, default 1920x1080
#   LOOK_SCALE   Qt scale factor, default 1
#   LOOK_MODS    more add-on folders to link in, separated by :
#   LOOK_KILL    seconds after which FreeCAD is killed hard (kill -9)
set -u
SCRIPT=$(realpath "$1"); LIMIT=${2:-60}
HERE=$(dirname "$(realpath "$0")"); ADDON=$(dirname "$HERE")
SIZE=${LOOK_SIZE:-1920x1080}; W=${SIZE%x*}; H=${SIZE#*x}
WORK=${LOOK_WORK:-$(mktemp -d)}; mkdir -p "$WORK/home/Mod" "$WORK/run" "$WORK/out"; chmod 700 "$WORK/run"; rm -f "$WORK/out/log.txt"
[ -z "${LOOK_NOPACK:-}" ] && ln -sfn "$ADDON" "$WORK/home/Mod/$(basename "$ADDON")"
IFS=:; for m in ${LOOK_MODS:-}; do ln -sfn "$m" "$WORK/home/Mod/$(basename "$m")"; done; unset IFS
FREE=$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)
[ "$FREE" -lt 1500 ] && { echo "only $FREE MB memory available, need 1500: try later"; exit 3; }
pgrep -x "freecad|FreeCAD" >/dev/null && { echo "a FreeCAD is already running: only one at a time"; exit 4; }
D=${LOOK_DISPLAY:-78}
[ -e "/tmp/.X11-unix/X$D" ] && { echo "display :$D is in use"; exit 5; }
KILL="timeout -k 5 $LIMIT"; [ -n "${LOOK_KILL:-}" ] && KILL="timeout -s KILL $LOOK_KILL"
cat > "$WORK/inner.sh" <<IN
Xwayland :$D -geometry ${W}x$H -noreset >"$WORK/xwayland.log" 2>&1 & X=\$!
for i in 1 2 3 4 5 6 7 8 9 10; do [ -e /tmp/.X11-unix/X$D ] && break; sleep 0.5; done
DISPLAY=:$D QT_QPA_PLATFORM=xcb $KILL freecad "$SCRIPT"
echo "freecad ended with \$?"; cat "$WORK/out/log.txt" 2>/dev/null
kill \$X
IN
env -i PATH="$PATH" LANG=C.UTF-8 USER="$USER" HOME="$WORK/home" XDG_RUNTIME_DIR="$WORK/run" \
  XDG_CONFIG_HOME="$WORK/home/.config" XDG_DATA_HOME="$WORK/home/.local/share" XDG_CACHE_HOME="$WORK/home/.cache" \
  FREECAD_USER_HOME="$WORK/home" LOOK_ADDON="$ADDON" LOOK_OUT="$WORK/out" LOOK_ARG="${LOOK_ARG:-}" \
  QT_SCALE_FACTOR="${LOOK_SCALE:-1}" PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 \
  dbus-run-session -- kwin_wayland --virtual --width "$W" --height "$H" --socket look-wl --no-lockscreen \
  --no-global-shortcuts --no-kactivities --exit-with-session "/bin/sh $WORK/inner.sh" 2>"$WORK/err.log"
