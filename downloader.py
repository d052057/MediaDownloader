import os
import subprocess
import config


def run_live(cmd):
    """Run a command and print its output line by line, so the GUI can show it."""
    with subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          text=True, encoding="utf-8", errors="replace") as process:
        for line in process.stdout:
            print(line, end="")
    return process.returncode


def fetch_items(url):
    print("\nScanning URL for media items...")
    cmd = [config.YTDLP_PATH] + config.ARGS_FETCH_ITEMS + [url]
    result = subprocess.run(cmd, capture_output=True,
                            text=True, encoding="utf-8", errors="replace")

    if result.returncode != 0:
        print("Error scanning URL:")
        print(result.stderr)
        return []

    items = []
    with open(config.QUEUE_FILE, "w", encoding="utf-8") as f:
        for line in result.stdout.splitlines():
            line = line.strip()
            if "|" in line:
                vid_id, webpage_url = line.split("|", 1)
                items.append((vid_id, webpage_url))
                f.write(f"{vid_id}|{webpage_url}\n")

    print(f"Saved {len(items)} item(s) to {config.QUEUE_FILE}")
    return items


def load_failed_items():
    if not os.path.exists(config.FAILED_FILE):
        return []

    items = []
    seen_urls = set()
    with open(config.FAILED_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split("|")
            if len(parts) == 3:
                _, vid_id, webpage_url = parts
            elif len(parts) == 2:
                vid_id, webpage_url = parts
            else:
                continue

            if webpage_url not in seen_urls:
                seen_urls.add(webpage_url)
                items.append((vid_id, webpage_url))

    return items


def _append_failed_unique(entry, target_url):
    existing_lines = []
    if os.path.exists(config.FAILED_FILE):
        with open(config.FAILED_FILE, "r", encoding="utf-8") as f:
            existing_lines = [line.strip() for line in f if line.strip()]

    for line in existing_lines:
        if target_url in line:
            return

    with open(config.FAILED_FILE, "a", encoding="utf-8") as f:
        f.write(entry + "\n")


def download_items(items, site_name, want_subs, mode, audio_format, is_retry=False):
    os.makedirs(config.STORAGE_DIR, exist_ok=True)
    still_failed = []

    for index, (vid_id, target_url) in enumerate(items, start=1):
        print(f"\n[{index}/{len(items)}] Downloading ({site_name}) | ID: {vid_id}")

        cmd = [config.YTDLP_PATH] + config.ARGS_BASE

        if mode == "A":
            cmd += config.ARGS_AUDIO_BASE + ["--audio-format", audio_format]
        elif mode == "V":
            cmd += config.ARGS_VIDEO_ONLY
        elif mode == "VA":
            cmd += config.ARGS_SEPARATE_VA
        else:
            cmd += config.ARGS_VIDEO

        if want_subs:
            cmd += config.ARGS_SUBS
            if mode == "M":
                cmd.append("--embed-subs")

        cmd.append(target_url)

        if run_live(cmd) != 0:
            print(f"Failed: {vid_id}")
            entry = f"{site_name}|{vid_id}|{target_url}"
            still_failed.append(entry)
            if not is_retry:
                _append_failed_unique(entry, target_url)

    if is_retry:
        if still_failed:
            with open(config.FAILED_FILE, "w", encoding="utf-8") as f:
                for entry in still_failed:
                    f.write(entry + "\n")
            print(f"\n{len(still_failed)} item(s) still failed and remain in failed_ids.txt.")
        else:
            if os.path.exists(config.FAILED_FILE):
                os.remove(config.FAILED_FILE)
            print("\nAll failed items downloaded successfully! failed_ids.txt has been cleared.")
