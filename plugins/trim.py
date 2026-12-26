import tkinter as tk
from tkinter import messagebox, ttk

import plugin_api as api
from trim_video import ask_time

TITLE = "Trim"


def clock(seconds):
    return f"{seconds // 3600:02}:{seconds % 3600 // 60:02}:{seconds % 60:02}"


def build(tab, app):
    source, exact = tk.StringVar(), tk.BooleanVar()
    sliders = []

    def update(_=None):
        for name, label, scale in sliders:
            label.config(text=f"{name}: {clock(int(scale.get()))}")

    def choose():
        path = api.pick_file()
        if not path:
            return
        try:
            length = api.duration(path)
        except (RuntimeError, OSError) as e:
            messagebox.showerror("Error", str(e))
            return
        source.set(path)
        for _, _, scale in sliders:
            scale.config(to=length)
        sliders[0][2].set(0)
        sliders[1][2].set(length)
        update()

    def trim():
        path = source.get()
        first, last = (int(s[2].get()) for s in sliders)
        if not path or last <= first:
            messagebox.showwarning("Trim", "Choose a video, with stop later than start.")
            return
        args = ["-ss", str(first), "-i", path, "-t", str(last - first)]
        if not exact.get():
            args += ["-c", "copy"]
        ext = path.rsplit(".", 1)[-1]
        app.run(lambda: api.ffmpeg(args, api.new_name(path, f"_trim_{first}-{last}", ext)))

    app.button(tab, "Choose video...", choose)
    ttk.Label(tab, textvariable=source, wraplength=520).pack()
    for name in ("Start", "Stop"):
        label = ttk.Label(tab)
        label.pack()
        scale = tk.Scale(tab, from_=0, to=1, orient="horizontal", showvalue=False,
                         command=update)
        scale.pack(fill="x", padx=10)
        scale.bind("<Button-1>", lambda e, s=scale: s.focus_set())
        sliders.append((name, label, scale))
    ttk.Checkbutton(tab, text="Frame-accurate (slower)", variable=exact).pack()
    app.button(tab, "Trim", trim)
    update()


def run_text():
    path = api.ask_file("video")
    if not path:
        return
    first, last = ask_time("Start time"), ask_time("End time")
    if last <= first:
        print("End time must be later than start time.")
        return
    args = ["-ss", str(first), "-i", path, "-t", str(last - first)]
    if api.ask_choice("Frame-accurate cut?", ["n", "y"]) == "n":
        args += ["-c", "copy"]
    ext = path.rsplit(".", 1)[-1]
    api.ffmpeg(args, api.new_name(path, f"_trim_{first}-{last}", ext))
