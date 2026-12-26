#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

if command -v py >/dev/null 2>&1; then
    PY=py
    OUT=dist/windows
else
    PY=python3
    OUT=dist/linux
fi
if [ -f "$HOME/venv/bin/activate" ]; then
    source "$HOME/venv/bin/activate"
fi
$PY -m PyInstaller --noconfirm --onefile --console  --distpath "$OUT" --name MediaDownloaderText main.py
$PY -m PyInstaller --noconfirm --onefile --windowed --distpath "$OUT" --name MediaDownloader gui.py