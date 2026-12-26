import tkinter as tk
from tkinter import ttk

import plugin_api as api

TITLE = "Convert"
EVEN = ["-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2"]
FORMATS = {  # add a line here for a new format
    "mp4": EVEN + ["-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac"],
    "mkv": ["-c:v", "libx264", "-crf", "20", "-c:a", "aac"],
    "webm": ["-c:v", "libvpx-vp9", "-crf", "32", "-b:v", "0", "-c:a", "libopus"],
    "mp3": ["-vn", "-c:a", "libmp3lame", "-q:a", "2"],
    "wav": ["-vn"],
    "flac": ["-vn", "-c:a", "flac"],
}


def build(tab, app):
    source, target = tk.StringVar(), tk.StringVar(value="mp4")

    def choose():
        path = api.pick_file(api.MEDIA_EXTENSIONS + api.AUDIO_EXTENSIONS)
        if path:
            source.set(path)

    def convert():
        path, ext = source.get(), target.get()
        if path:
            app.run(lambda: api.ffmpeg(["-i", path, *FORMATS[ext]],
                                       api.new_name(path, "_converted", ext)))

    app.button(tab, "Choose file...", choose)
    ttk.Label(tab, textvariable=source, wraplength=520).pack()
    ttk.Combobox(tab, textvariable=target, values=list(FORMATS),
                 state="readonly", width=8).pack()
    app.button(tab, "Convert", convert)


def run_text():
    path = api.ask_file("file", api.MEDIA_EXTENSIONS + api.AUDIO_EXTENSIONS)
    if path:
        ext = api.ask_choice("Convert to", FORMATS)
        api.ffmpeg(["-i", path, *FORMATS[ext]], api.new_name(path, "_converted", ext))
