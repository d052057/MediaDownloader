# MediaDownloader (v5)

A cross-platform (macOS, Windows, Linux) modular Python interface for `yt-dlp` and `ffmpeg`.

## Folder Structure
- `main.py` — Interactive menu (`Download`, `Retry Failed`, `Update Tools`, `Quit`)
- `config.py` — Cross-platform binary paths, `cookies.txt` detection, and modular `yt-dlp` arguments
- `url_parser.py` — Parses input URLs and identifies source platforms
- `downloader.py` — Scans playlists/videos, downloads media, and manages duplicate-free `failed_ids.txt`
- `updater.py` — Updates `yt-dlp` (`-U`) and downloads the latest standalone `ffmpeg` build via `evermeet.cx` JSON info API (macOS) or `gyan.dev` (Windows)
- `storage/` — Default destination folder for downloaded media

## Setup & Usage
1. Place `yt-dlp` and `ffmpeg` (or `yt-dlp.exe` and `ffmpeg.exe` on Windows) inside this folder, or ensure they are in your system `PATH`.
2. (Optional) Place a Netscape-formatted `cookies.txt` file in this folder for automatic authentication.
3. Run:
   - **macOS / Linux:** `python3 main.py`
   - **Windows:** `python main.py`
4. To update `yt-dlp` and `ffmpeg` anytime, choose **Option 3** in the menu or run `python3 updater.py`.

##
to run:
linux: python3 main.py
windows: py main.py

# MediaDownloader
