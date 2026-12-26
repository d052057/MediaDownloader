import os
import shutil
import subprocess

import config

MEDIA_EXTENSIONS = (".mp4", ".mkv", ".webm", ".mov", ".avi", ".m4v")


def get_storage_folder():
    # Use the folder from config.py if one of these names exists, otherwise ask.
    for name in ("DOWNLOAD_DIR", "DOWNLOADS_DIR", "OUTPUT_DIR", "STORAGE_DIR"):
        folder = getattr(config, name, None)
        if folder and os.path.isdir(folder):
            return str(folder)
    while True:
        folder = input("Enter storage folder path (or 'back'): ").strip().strip('"')
        if folder.lower() == "back":
            return None
        if os.path.isdir(folder):
            return folder
        print("Folder not found.")


def find_ffmpeg():
    if config.FFMPEG_DIR:
        exe = "ffmpeg.exe" if os.name == "nt" else "ffmpeg"
        path = os.path.join(str(config.FFMPEG_DIR), exe)
        if os.path.isfile(path):
            return path
    return shutil.which("ffmpeg")


def choose_video_file(folder):
    files = sorted(
        os.path.relpath(os.path.join(root, name), folder)
        for root, _, names in os.walk(folder)
        for name in names
        if name.lower().endswith(MEDIA_EXTENSIONS)
    )
    if not files:
        print(f"No video files found in {folder}")
        return None

    print(f"\nVideo files in {folder}:")
    for number, name in enumerate(files, 1):
        print(f"  {number}. {name}")

    while True:
        choice = input("Enter file number or filename (or 'back'): ").strip().strip('"')
        if choice.lower() == "back":
            return None
        if choice in files:
            return os.path.join(folder, choice)
        if choice.isdecimal() and 1 <= int(choice) <= len(files):
            return os.path.join(folder, files[int(choice) - 1])
        print("No such file.")


def ask_time(prompt_text):
    while True:
        text = input(f"{prompt_text} (HH:MM:SS): ").strip()
        parts = text.split(":")
        if len(parts) == 3 and all(p.isdecimal() for p in parts):
            hours, minutes, seconds = map(int, parts)
            if minutes < 60 and seconds < 60:
                return hours * 3600 + minutes * 60 + seconds
        print("Invalid time. Example: 00:01:30")


def trim_video(source, start, end, exact=False):
    """Trim source from start to end (in seconds). Returns the new file's path."""
    ffmpeg = find_ffmpeg()
    if not ffmpeg:
        raise RuntimeError("FFmpeg not found.")
    if end <= start:
        raise ValueError("End time must be later than start time.")

    base, ext = os.path.splitext(source)
    output = f"{base}_trim_{start}-{end}{ext}"
    counter = 2
    while os.path.exists(output):
        output = f"{base}_trim_{start}-{end}_{counter}{ext}"
        counter += 1

    command = [ffmpeg, "-hide_banner", "-loglevel", "error", "-n",
               "-ss", str(start), "-i", source, "-t", str(end - start)]
    if not exact:
        command += ["-c", "copy"]
    command.append(output)

    result = subprocess.run(command, capture_output=True, text=True, errors="replace")
    if result.returncode != 0:
        raise RuntimeError(f"Trim failed: {result.stderr.strip()}")
    return output


def handle_trim_video():
    if not find_ffmpeg():
        print("\nFFmpeg not found. Try option 3 to update/install it.")
        return

    folder = get_storage_folder()
    if not folder:
        return
    source = choose_video_file(folder)
    if not source:
        return

    start = ask_time("Start time")
    while True:
        end = ask_time("End time")
        if end > start:
            break
        print("End time must be later than start time.")

    answer = input("Frame-accurate cut? (slower, re-encodes) (y/N): ").strip().lower()

    print("\nTrimming...")
    try:
        output = trim_video(source, start, end, exact=answer in ("y", "yes"))
        print(f"Saved: {output}")
    except (RuntimeError, ValueError, OSError) as e:
        print(e)


if __name__ == "__main__":
    handle_trim_video()
