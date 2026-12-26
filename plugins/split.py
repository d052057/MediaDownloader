import tkinter as tk
from tkinter import ttk

import plugin_api as api

TITLE = "Split"
AUDIO = {
    "mp3": ["-c:a", "libmp3lame", "-q:a", "2"],
    "m4a": ["-c:a", "aac", "-b:a", "192k"],
    "wav": [],
    "flac": ["-c:a", "flac"],
}


def build(tab, app):
    source, target = tk.StringVar(), tk.StringVar(value="mp3")

    def choose():
        path = api.pick_file()
        if path:
            source.set(path)

    def split():
        path, kind = source.get(), target.get()
        if not path:
            return
        video_ext = path.rsplit(".", 1)[-1]

        def task():
            # Picture only, copied without quality loss
            api.ffmpeg(["-i", path, "-map", "0:v:0", "-c", "copy"],
                       api.new_name(path, "_video", video_ext))
            # Sound only
            api.ffmpeg(["-i", path, "-map", "0:a:0", *AUDIO[kind]],
                       api.new_name(path, "_audio", kind))

        app.run(task)

    app.button(tab, "Choose video...", choose)
    ttk.Label(tab, textvariable=source, wraplength=520).pack()
    ttk.Label(tab, text="Audio format").pack()
    ttk.Combobox(tab, textvariable=target, values=list(AUDIO),
                 state="readonly", width=8).pack()
    app.button(tab, "Split", split)


def run_text():
    path = api.ask_file("video")
    if path:
        kind = api.ask_choice("Audio format", AUDIO)
        video_ext = path.rsplit(".", 1)[-1]
        api.ffmpeg(["-i", path, "-map", "0:v:0", "-c", "copy"],
                   api.new_name(path, "_video", video_ext))
        api.ffmpeg(["-i", path, "-map", "0:a:0", *AUDIO[kind]],
                   api.new_name(path, "_audio", kind))
