"""Helpers for plugins. This file is built into the app."""
import math
import os
import re
import subprocess
from tkinter import filedialog, messagebox, ttk  # noqa: F401

import config
from downloader import run_live
from trim_video import MEDIA_EXTENSIONS, find_ffmpeg

AUDIO_EXTENSIONS = (".mp3", ".m4a", ".wav", ".flac", ".opus", ".ogg", ".aac", ".webm")


def pick_file(extensions=MEDIA_EXTENSIONS):
    patterns = " ".join("*" + e for e in extensions)
    return filedialog.askopenfilename(
        initialdir=config.STORAGE_DIR,
        filetypes=[("Media files", patterns), ("All files", "*.*")])


def new_name(source, suffix, ext):
    """Return an output path that does not overwrite an existing file."""
    base = os.path.splitext(source)[0] + suffix
    path, number = f"{base}.{ext}", 2
    while os.path.exists(path):
        path, number = f"{base}_{number}.{ext}", number + 1
    return path


def require_ffmpeg():
    ffmpeg = find_ffmpeg()
    if not ffmpeg:
        raise RuntimeError("FFmpeg not found.")
    return ffmpeg


def ffmpeg(args, output):
    command = [require_ffmpeg(), "-hide_banner", "-nostdin", "-loglevel", "error",
               "-stats", "-n", *args, output]
    if run_live(command) != 0:
        if os.path.exists(output):
            os.remove(output)  # don't leave a broken file behind
        raise RuntimeError("FFmpeg failed. See the messages above.")
    print(f"Saved: {output}")


def duration(path):
    text = subprocess.run([require_ffmpeg(), "-hide_banner", "-i", path],
                          capture_output=True, text=True, encoding="utf-8",
                          errors="replace").stderr
    match = re.search(r"Duration: (\d+):(\d+):(\d+\.\d+)", text)
    if not match:
        raise RuntimeError("Could not read the video length.")
    h, m, s = match.groups()
    return math.ceil(int(h) * 3600 + int(m) * 60 + float(s))


# ---------- text mode ----------
def ask_file(label="file", extensions=MEDIA_EXTENSIONS):
    """List files in storage and return the chosen path, or None."""
    files = sorted(f for f in os.listdir(config.STORAGE_DIR)
                   if f.lower().endswith(extensions))
    for number, name in enumerate(files, 1):
        print(f"  {number}. {name}")
    while True:
        text = input(f"Choose {label}: number or full path (or 'back'): ").strip().strip('"')
        if text.lower() == "back":
            return None
        if text.isdecimal() and 1 <= int(text) <= len(files):
            return os.path.join(config.STORAGE_DIR, files[int(text) - 1])
        if os.path.isfile(text):
            return text
        print("No such file.")


def ask_choice(label, choices):
    choices = list(choices)
    while True:
        text = input(f"{label} ({'/'.join(choices)}) [{choices[0]}]: ").strip().lower()
        if not text:
            return choices[0]
        if text in choices:
            return text
