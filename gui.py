import glob
import importlib.util
import os
import queue
import subprocess
import sys
import threading
from types import SimpleNamespace
import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk

# Windows: stop a console window from flashing up for each yt-dlp/FFmpeg call
if os.name == "nt":
    class QuietPopen(subprocess.Popen):
        def __init__(self, *args, **kwargs):
            kwargs.setdefault("creationflags", subprocess.CREATE_NO_WINDOW)
            super().__init__(*args, **kwargs)
    subprocess.Popen = QuietPopen

import config
from downloader import download_items, fetch_items, load_failed_items
import plugin_api  # noqa: F401  (bundled for the plugins)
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


def load_plugins():
    """Add one tab for every .py file in the plugins folder."""
    folder = os.path.join(config.BASE_DIR, "plugins")
    app = SimpleNamespace(run=run_task, button=action_button)
    for path in sorted(glob.glob(os.path.join(glob.escape(folder), "*.py"))):
        name = os.path.basename(path)[:-3]
        tab = ttk.Frame(tabs, padding=8)
        try:
            spec = importlib.util.spec_from_file_location("plugin_" + name, path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            module.build(tab, app)
            tabs.add(tab, text=module.TITLE)
        except Exception as e:
            print(f"Plugin {name} failed to load: {e}")


root = tk.Tk()
root.title("Media Downloader")
os.makedirs(config.STORAGE_DIR, exist_ok=True)

tabs = ttk.Notebook(root)
tabs.pack(fill="x", padx=8, pady=8)
download_tab, update_tab = (ttk.Frame(tabs, padding=8) for _ in range(2))
tabs.add(download_tab, text="Download")
tabs.add(update_tab, text="Update")

url = tk.StringVar()
subs = tk.BooleanVar()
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

action_button(update_tab, "Update yt-dlp and FFmpeg", lambda: run_task(run_updates))

log = scrolledtext.ScrolledText(root, height=14, width=80)
log.pack(fill="both", expand=True, padx=8, pady=(0, 8))

sys.stdout = sys.stderr = LogWriter()
load_plugins()
poll()
root.mainloop()
