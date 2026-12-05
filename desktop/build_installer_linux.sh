#!/usr/bin/env bash
# بناء المثبّت على لينكس: electron-builder يجهّز المجلد، ثم makensis يصنع Setup.exe
set -e; cd "$(dirname "$0")"
VER=$(node -p "require('./package.json').version")
npx electron-builder --win dir --x64 --publish never
NSIS=$(ls -d ~/.cache/electron-builder/nsis/nsis-3*/ | head -1)
cp build/icon.ico build/icon.ico.tmp 2>/dev/null || true
NSISDIR="$NSIS" "$NSIS/linux/makensis" -V2 -DVERSION="$VER" -DSRCDIR="$(pwd)/dist/win-unpacked" -DOUTFILE="$(pwd)/dist/Fawateer-Setup-$VER.exe" build/installer-linux.nsi
rm -f build/icon.ico.tmp; ls -la dist/*.exe
