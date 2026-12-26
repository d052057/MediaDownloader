#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

if [ -f "$HOME/venv/bin/activate" ]; then
    source "$HOME/venv/bin/activate"
fi

if command -v py >/dev/null 2>&1; then
    PY=py
    OUT=dist/windows
else
    PY=python3
    OUT=dist/linux
fi

$PY -m PyInstaller --noconfirm --onefile --console  --distpath "$OUT" --name MediaDownloaderText main.py
$PY -m PyInstaller --noconfirm --onefile --windowed --distpath "$OUT" --name MediaDownloader gui.py

mkdir -p "$OUT/plugins"
cp plugins/*.py "$OUT/plugins/"

echo "Build finished. Files are in $OUT"