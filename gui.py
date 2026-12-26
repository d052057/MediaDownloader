import math
import os
import queue
import re
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk

# Windows: stop a console window from flashing up for each yt-dlp/FFmpeg call
if os.name == "nt":
    class QuietPopen(subprocess.Popen):
        def __init__(self, *args, **kwargs):
            kwargs.setdefault("creationflags", subprocess.CREATE_NO_WINDOW)
            super().__init__(*args, **kwargs)
    subprocess.Popen = QuietPopen

import config
from downloader import download_items, fetch_items, load_failed_items
from trim_video import MEDIA_EXTENSIONS, find_ffmpeg, trim_video
from updater import run_updates
from url_parser import parse_source_url

MODES = {"Video + audio": "M", "Video only": "V", "Audio only": "A",
         "Separate video and audio": "VA"}
messages = queue.Queue()
buttons = []


class LogWriter:
    def write(self, text):
        messages.put(text)

    def flush(self):
        pass


def run_task(task):
    for b in buttons:
        b.config(state="disabled")

    def worker():
        try:
            task()
        except Exception as e:
            print(f"Error: {e}")
        messages.put(None)  # finished

    threading.Thread(target=worker, daemon=True).start()


def poll():
    while not messages.empty():
        text = messages.get()
        if text is None:
            for b in buttons:
                b.config(state="normal")
        else:
            log.insert("end", text)
            log.see("end")
    root.after(100, poll)


def action_button(parent, text, command):
    b = ttk.Button(parent, text=text, command=command)
    b.pack(pady=8)
    buttons.append(b)
    return b


def options():
    return dict(want_subs=subs.get(), mode=MODES[mode.get()], audio_format=audio.get())


def start_download():
    try:
        info = parse_source_url(url.get())
    except ValueError as e:
        messagebox.showerror("Invalid URL", str(e))
        return
    chosen = options()

    def task():
        items = fetch_items(info["clean_url"])
        if items:
            download_items(items, info["site_name"], **chosen)
            print("\nBatch complete!")

    run_task(task)


def start_retry():
    items = load_failed_items()
    if not items:
        messagebox.showinfo("Retry", "No failed IDs found.")
        return
    chosen = options()
    run_task(lambda: download_items(items, "Retry", is_retry=True, **chosen))


def clock(seconds):
    return f"{seconds // 3600:02}:{seconds % 3600 // 60:02}:{seconds % 60:02}"


def update_times(_=None):
    start_label.config(text=f"Start: {clock(int(start.get()))}")
    end_label.config(text=f"Stop: {clock(int(end.get()))}")


def pick_file():
    patterns = " ".join("*" + e for e in MEDIA_EXTENSIONS)
    path = filedialog.askopenfilename(
        initialdir=config.STORAGE_DIR,
        filetypes=[("Video files", patterns), ("All files", "*.*")])
    ffmpeg = find_ffmpeg()
    if not path:
        return
    if not ffmpeg:
        messagebox.showerror("Error", "FFmpeg not found.")
        return
    info = subprocess.run([ffmpeg, "-hide_banner", "-i", path], capture_output=True,
                          text=True, encoding="utf-8", errors="replace").stderr
    match = re.search(r"Duration: (\d+):(\d+):(\d+\.\d+)", info)
    if not match:
        messagebox.showerror("Error", "Could not read the video length.")
        return
    h, m, s = match.groups()
    length = math.ceil(int(h) * 3600 + int(m) * 60 + float(s))
    source.set(path)
    start.config(to=length)
    end.config(to=length)
    start.set(0)
    end.set(length)
    update_times()


def start_trim():
    path, first, last, precise = source.get(), int(start.get()), int(end.get()), exact.get()
    if not path or last <= first:
        messagebox.showwarning("Trim", "Choose a video, with stop later than start.")
        return
    run_task(lambda: print(f"Saved: {trim_video(path, first, last, precise)}"))


def make_slider(parent):
    label = ttk.Label(parent)
    label.pack()
    scale = tk.Scale(parent, from_=0, to=1, orient="horizontal", showvalue=False,
                     command=update_times)
    scale.pack(fill="x", padx=10)
    scale.bind("<Button-1>", lambda e: scale.focus_set())
    return label, scale


root = tk.Tk()
root.title("Media Downloader")
os.makedirs(config.STORAGE_DIR, exist_ok=True)

tabs = ttk.Notebook(root)
tabs.pack(fill="x", padx=8, pady=8)
download_tab, trim_tab, update_tab = (ttk.Frame(tabs, padding=8) for _ in range(3))
tabs.add(download_tab, text="Download")
tabs.add(trim_tab, text="Trim")
tabs.add(update_tab, text="Update")

url, source = tk.StringVar(), tk.StringVar()
subs, exact = tk.BooleanVar(), tk.BooleanVar()
mode = tk.StringVar(value="Video + audio")
audio = tk.StringVar(value="mp3")

ttk.Label(download_tab, text="Video or playlist URL").pack(anchor="w")
ttk.Entry(download_tab, textvariable=url, width=70).pack(fill="x")
ttk.Combobox(download_tab, textvariable=mode, values=list(MODES),
             state="readonly", width=28).pack(pady=4)
ttk.Label(download_tab, text="Audio format (for Audio only)").pack()
ttk.Combobox(download_tab, textvariable=audio, values=["mp3", "flac"],
             state="readonly", width=8).pack()
ttk.Checkbutton(download_tab, text="Download subtitles", variable=subs).pack(pady=4)
action_button(download_tab, "Download", start_download)
action_button(download_tab, "Retry failed", start_retry)

action_button(trim_tab, "Choose video...", pick_file)
ttk.Label(trim_tab, textvariable=source, wraplength=520).pack()
start_label, start = make_slider(trim_tab)
end_label, end = make_slider(trim_tab)
ttk.Checkbutton(trim_tab, text="Frame-accurate (slower)", variable=exact).pack()
action_button(trim_tab, "Trim", start_trim)

action_button(update_tab, "Update yt-dlp and FFmpeg", lambda: run_task(run_updates))

log = scrolledtext.ScrolledText(root, height=14, width=80)
log.pack(fill="both", expand=True, padx=8, pady=(0, 8))

sys.stdout = sys.stderr = LogWriter()
update_times()
poll()
root.mainloop()
