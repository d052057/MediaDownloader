import tkinter as tk
from tkinter import ttk

import plugin_api as api

TITLE = "Merge"


def build(tab, app):
    video, voice = tk.StringVar(), tk.StringVar()
    target = tk.StringVar(value="mp4")

    def choose(variable, extensions):
        path = api.pick_file(extensions)
        if path:
            variable.set(path)

    def merge():
        v, a, ext = video.get(), voice.get(), target.get()
        if not (v and a):
            return
        # Keep the picture as is; the chosen audio replaces the video's own sound
        audio = "aac" if ext == "mp4" else "copy"
        args = ["-i", v, "-i", a, "-map", "0:v:0", "-map", "1:a:0",
                "-c:a", audio]
        if ext == "mkv" or v.lower().endswith((".mp4", ".m4v", ".mov")):
            args += ["-c:v", "copy"]
        else:  # e.g. webm to mp4: convert the picture so it fits
            args += ["-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2",
                     "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p"]
        app.run(lambda: api.ffmpeg(args, api.new_name(v, "_merged", ext)))

    app.button(tab, "Choose video...", lambda: choose(video, api.MEDIA_EXTENSIONS))
    ttk.Label(tab, textvariable=video, wraplength=520).pack()
    app.button(tab, "Choose voice/audio...", lambda: choose(voice, api.AUDIO_EXTENSIONS))
    ttk.Label(tab, textvariable=voice, wraplength=520).pack()
    ttk.Combobox(tab, textvariable=target, values=["mp4", "mkv"],
                 state="readonly", width=8).pack()
    app.button(tab, "Merge", merge)
