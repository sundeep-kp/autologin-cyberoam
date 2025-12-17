#!/bin/bash
set -e
pkill -f AutoLoginC-x86_64.AppImage || true
rm -f AutoLoginC-x86_64.AppImage

APPDIR="$(pwd)/AppDir"

echo "[*] Syncing daemon"
cp ../daemon/autologin.sh "$APPDIR/usr/bin/autologin.sh"
chmod +x "$APPDIR/usr/bin/autologin.sh"

echo "[*] Syncing GUI"
cp ../gui/dist/autologinc-gui "$APPDIR/usr/bin/autologinc-gui"
chmod +x "$APPDIR/usr/bin/autologinc-gui"

echo "[*] Building AppImage"
ARCH=x86_64 ./appimagetool-x86_64.AppImage "$APPDIR"
