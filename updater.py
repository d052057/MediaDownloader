import json
import os
import platform
import shutil
import subprocess
import tempfile
import zipfile
import config
from downloader import run_live

FFMPEG_TOOLS = ("ffmpeg", "ffprobe", "ffplay")


def update_ytdlp():
    print("\n--- Updating yt-dlp ---")
    if not os.path.exists(config.YTDLP_PATH):
        print(f"yt-dlp not found at {config.YTDLP_PATH}")
        return

    try:
        run_live([config.YTDLP_PATH, "-U"])
    except Exception as e:
        print(f"Failed to update yt-dlp: {e}")


def update_ffmpeg_macos():
    print("\n--- Updating FFmpeg, FFprobe & FFplay (macOS - evermeet.cx) ---")
    headers = "Mozilla/5.0"

    for tool in FFMPEG_TOOLS:
        info_url = f"https://evermeet.cx/ffmpeg/info/{tool}/release"
        target_bin = os.path.join(config.BASE_DIR, tool)

        try:
            info_res = subprocess.run(
                ["curl", "-fsSL", "-A", headers, info_url],
                capture_output=True,
                text=True,
                check=True,
            )
            data = json.loads(info_res.stdout)

            zip_url = data["download"]["zip"]["url"]
            version = data.get("version", "latest")
            print(f"Downloading macOS {tool} ({version})...")

            with tempfile.TemporaryDirectory() as tmp_dir:
                archive_path = os.path.join(tmp_dir, f"{tool}.zip")
                subprocess.run(
                    ["curl", "-fsSL", "-A", headers, "-o", archive_path, zip_url],
                    check=True,
                )

                with zipfile.ZipFile(archive_path, "r") as zf:
                    zf.extract(tool, tmp_dir)

                extracted_bin = os.path.join(tmp_dir, tool)
                if os.path.exists(extracted_bin):
                    shutil.move(extracted_bin, target_bin)
                    os.chmod(target_bin, 0o755)
                    subprocess.run(
                        ["xattr", "-d", "com.apple.quarantine", target_bin],
                        stderr=subprocess.DEVNULL,
                    )
                    print(f"{tool} updated successfully to {version} at: {target_bin}")
                else:
                    print(f"Could not find extracted {tool} binary.")
        except Exception as e:
            print(f"Failed to update {tool} on macOS: {e}")


def update_ffmpeg_windows():
    machine = platform.machine().lower()
    if machine in ("arm64", "aarch64"):
        arch_tag = "winarm64"
    else:
        arch_tag = "win64"

    print(f"\n--- Updating FFmpeg, FFprobe & FFplay (Windows {arch_tag} - BtbN GPL) ---")
    url = f"https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-{arch_tag}-gpl.zip"
    target_exes = {f"bin/{tool}.exe": tool for tool in FFMPEG_TOOLS}

    try:
        with tempfile.TemporaryDirectory() as tmp_dir:
            archive_path = os.path.join(tmp_dir, "ffmpeg.zip")
            print(f"Downloading latest BtbN {arch_tag} GPL release (this may take a moment)...")
            subprocess.run(
                ["curl", "-fsSL", "-L", "-o", archive_path, url],
                check=True,
            )

            print("Extracting ffmpeg.exe, ffprobe.exe, and ffplay.exe...")
            found = set()
            with zipfile.ZipFile(archive_path, "r") as zf:
                for member in zf.namelist():
                    for suffix, tool in target_exes.items():
                        if member.endswith(suffix):
                            target_bin = os.path.join(config.BASE_DIR, f"{tool}.exe")
                            with zf.open(member) as source, open(target_bin, "wb") as dest:
                                shutil.copyfileobj(source, dest)
                            found.add(tool)
                            print(f"{tool}.exe updated successfully at: {target_bin}")

            missing = set(FFMPEG_TOOLS) - found
            for tool in missing:
                print(f"Could not find {tool}.exe inside the downloaded zip.")
    except Exception as e:
        print(f"Failed to update FFmpeg suite on Windows: {e}")


def update_ffmpeg_linux():
    machine = platform.machine().lower()
    is_wsl = "microsoft" in platform.release().lower()
    env_label = "WSL" if is_wsl else "Linux"

    if machine in ("x86_64", "amd64"):
        arch_tag = "linux64"
    elif machine in ("aarch64", "arm64"):
        arch_tag = "linuxarm64"
    else:
        print(f"\nUnsupported Linux architecture ({machine}) for BtbN pre-built binaries.")
        return

    print(f"\n--- Updating FFmpeg, FFprobe & FFplay ({env_label} {arch_tag} - BtbN GPL) ---")
    url = f"https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-{arch_tag}-gpl.tar.xz"

    try:
        with tempfile.TemporaryDirectory() as tmp_dir:
            archive_path = os.path.join(tmp_dir, "ffmpeg.tar.xz")
            print(f"Downloading latest BtbN {arch_tag} GPL release...")
            subprocess.run(
                ["curl", "-fsSL", "-L", "-o", archive_path, url],
                check=True,
            )

            print("Extracting archive...")
            subprocess.run(
                ["tar", "-xf", archive_path, "-C", tmp_dir],
                check=True,
            )

            extracted_folder = os.path.join(tmp_dir, f"ffmpeg-master-latest-{arch_tag}-gpl", "bin")
            for tool in FFMPEG_TOOLS:
                src_bin = os.path.join(extracted_folder, tool)
                target_bin = os.path.join(config.BASE_DIR, tool)
                if os.path.exists(src_bin):
                    shutil.move(src_bin, target_bin)
                    os.chmod(target_bin, 0o755)
                    print(f"{tool} updated successfully at: {target_bin}")
                else:
                    print(f"Could not find {tool} inside the extracted BtbN archive.")
    except Exception as e:
        print(f"Failed to update FFmpeg suite on {env_label}: {e}")


def run_updates():
    system = platform.system()
    update_ytdlp()

    if system == "Darwin":
        update_ffmpeg_macos()
    elif system == "Windows":
        update_ffmpeg_windows()
    elif system == "Linux":
        update_ffmpeg_linux()
    else:
        print(f"\nUnsupported operating system: {system}")

    print("\nAll update checks complete!")


if __name__ == "__main__":
    run_updates()
