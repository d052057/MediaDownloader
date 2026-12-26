import glob
import importlib.util
import os
import sys
import config
import plugin_api  # noqa: F401  (bundled for the plugins)
from url_parser import parse_source_url
from downloader import fetch_items, load_failed_items, download_items
from updater import run_updates


def ask_yes_no(prompt_text, default=False):
    hint = "(Y/n)" if default else "(y/N)"
    while True:
        choice = input(f"{prompt_text} {hint}: ").strip().lower()
        if choice == "":
            return default
        if choice in ("y", "yes"):
            return True
        if choice in ("n", "no"):
            return False
        print("Please enter 'y', 'n', or press Enter for default.")


def get_download_preferences():
    want_subs = ask_yes_no("Download subtitles/CC?", default=False)

    while True:
        print("\nSelect download mode:")
        print("  [M]  Merged Video + Audio (Default)")
        print("  [V]  Video only (no audio)")
        print("  [A]  Audio only (MP3/FLAC)")
        print("  [VA] Both Video & Audio as separate files")
        mode = input("Choice [M/v/a/va]: ").strip().upper()

        if mode == "":
            mode = "M"
        if mode in ("M", "V", "A", "VA"):
            break
        print("Invalid choice. Please enter M, V, A, VA, or press Enter for default.")

    audio_format = "mp3"
    if mode == "A":
        fmt_input = input("Choose audio format (mp3/flac) [default: mp3]: ").strip().lower()
        if fmt_input in ["mp3", "flac"]:
            audio_format = fmt_input

    return want_subs, mode, audio_format


def handle_new_download():
    while True:
        raw_url = input("\nPaste Video or Playlist URL (or type 'back' to return): ").strip()
        if raw_url.lower() == "back":
            return
        try:
            url_info = parse_source_url(raw_url)
            print(f"Detected source: {url_info['site_name']} ({url_info['domain']})")
            break
        except ValueError as e:
            print(f"Error: {e}")

    want_subs, mode, audio_format = get_download_preferences()
    items = fetch_items(url_info["clean_url"])

    if items:
        download_items(
            items=items,
            site_name=url_info["site_name"],
            want_subs=want_subs,
            mode=mode,
            audio_format=audio_format,
            is_retry=False,
        )
        print("\nBatch complete!")


def handle_retry_failed():
    failed_items = load_failed_items()
    if not failed_items:
        print("\nNo failed IDs found in failed_ids.txt.")
        return

    print(f"\nFound {len(failed_items)} failed item(s) to retry.")
    want_subs, mode, audio_format = get_download_preferences()

    download_items(
        items=failed_items,
        site_name="Retry",
        want_subs=want_subs,
        mode=mode,
        audio_format=audio_format,
        is_retry=True,
    )


def print_status():
    cookies_status = "Detected" if os.path.exists(config.COOKIES_FILE) else "Not found"
    ffmpeg_status = "Detected" if config.FFMPEG_DIR else "Not found"
    print(f"  [Status] FFmpeg: {ffmpeg_status} | cookies.txt: {cookies_status}")


def load_plugins():
    """Load every plugin that has a run_text() function."""
    folder = os.path.join(config.BASE_DIR, "plugins")
    plugins = []
    for path in sorted(glob.glob(os.path.join(glob.escape(folder), "*.py"))):
        name = os.path.basename(path)[:-3]
        try:
            spec = importlib.util.spec_from_file_location("plugin_" + name, path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            if hasattr(module, "run_text"):
                plugins.append(module)
        except Exception as e:
            print(f"Plugin {name} failed to load: {e}")
    return plugins


def main_menu():
    os.makedirs(config.STORAGE_DIR, exist_ok=True)
    plugins = load_plugins()
    while True:
        print("\n===============================")
        print("   Media Downloader Menu")
        print("===============================")
        print_status()
        print("1. Download from URL (Video or Playlist)")
        print("2. Retry failed IDs (from failed_ids.txt)")
        print("3. Update yt-dlp & FFmpeg")
        for number, plugin in enumerate(plugins, 4):
            print(f"{number}. {plugin.TITLE}")
        print("Q. Quit / Exit")

        choice = input("\nSelect an option: ").strip().lower()

        if choice == "1":
            handle_new_download()
        elif choice == "2":
            handle_retry_failed()
        elif choice == "3":
            run_updates()
        elif choice.isdecimal() and 4 <= int(choice) < 4 + len(plugins):
            try:
                plugins[int(choice) - 4].run_text()
            except Exception as e:
                print(f"Error: {e}")
        elif choice in ("q", "quit", "exit"):
            print("Exiting downloader. Goodbye!")
            sys.exit(0)
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    main_menu()
