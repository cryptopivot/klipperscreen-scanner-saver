#!/bin/bash
# Lets KlipperScreen start with the scanner screen saver. Run it as your normal user, not with sudo.
#   ./install.sh          put it on
#   ./install.sh remove   take it off
# KlipperScreen's own files are not touched: this only adds one small file to its systemd service.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"; KS="$HOME/KlipperScreen"; PY="$HOME/.KlipperScreen-env/bin/python"
DIR=/etc/systemd/system/KlipperScreen.service.d; CONF="$DIR/scanner-saver.conf"
[ "$(id -u)" != 0 ] || { echo "Please run this without sudo."; exit 1; }
if [ "$1" = remove ]; then
    sudo rm -f "$CONF"; sudo systemctl daemon-reload; sudo systemctl restart KlipperScreen
    echo "Off. KlipperScreen has its own black screen back."; exit 0
fi
[ -f "$KS/screen.py" ] && [ -x "$PY" ] || { echo "KlipperScreen isn't in $KS, or its Python isn't in $HOME/.KlipperScreen-env"; exit 1; }
grep -q KS_XCLIENT /etc/systemd/system/KlipperScreen.service || { echo "Your KlipperScreen service is an older or different one, I don't know how to start it."; exit 1; }
"$PY" -m py_compile "$HERE"/knight.py "$HERE"/saver.py "$HERE"/start.py
sudo mkdir -p "$DIR"
printf '[Service]\nEnvironment="KS_XCLIENT=%s %s/start.py"\n' "$PY" "$HERE" | sudo tee "$CONF" > /dev/null
sudo systemctl daemon-reload; sudo systemctl restart KlipperScreen
echo "On. Now set the time in KlipperScreen: Settings, Screen Power Off Time."
