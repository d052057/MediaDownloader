import os
import shutil
import sys

# ==========================================
# PATH & CROSS-PLATFORM SETUP
# ==========================================
# In a PyInstaller .exe, use the folder that holds the .exe
BASE_DIR = os.path.dirname(os.path.abspath(
    sys.executable if getattr(sys, "frozen", False) else __file__))
IS_WINDOWS = os.name == "nt"

YTDLP_BIN = "yt-dlp.exe" if IS_WINDOWS else "yt-dlp"
FFMPEG_BIN = "ffmpeg.exe" if IS_WINDOWS else "ffmpeg"

# Check local folder first, then system PATH (e.g., /usr/local/bin on Linux/macOS)
YTDLP_PATH = os.path.join(BASE_DIR, YTDLP_BIN)
if not os.path.exists(YTDLP_PATH):
    YTDLP_PATH = shutil.which(YTDLP_BIN) or YTDLP_BIN

FFMPEG_LOCAL = os.path.join(BASE_DIR, FFMPEG_BIN)
FFMPEG_DIR = BASE_DIR if os.path.exists(FFMPEG_LOCAL) else os.path.dirname(shutil.which(FFMPEG_BIN) or "")

STORAGE_DIR = os.path.join(BASE_DIR, "storage")
QUEUE_FILE = os.path.join(BASE_DIR, "ytdlp.txt")
FAILED_FILE = os.path.join(BASE_DIR, "failed_ids.txt")
COOKIES_FILE = os.path.join(BASE_DIR, "cookies.txt")
YTDLP_CONF_FILE = os.path.join(BASE_DIR, "yt-dlp.conf")

# ==========================================
# YT-DLP ARGUMENTS
# ==========================================
OUTPUT_TEMPLATE = os.path.join(STORAGE_DIR, "%(title)s [%(id)s].%(ext)s")

# Prints "ID|FULL_URL" so the downloader works on YouTube AND other websites
ARGS_FETCH_ITEMS = [
    "--encoding", "utf-8",
    "--flat-playlist",
    "--print", "%(id)s|%(webpage_url)s",
    "--remote-components", "ejs:github",
]

# Base arguments applied to every download
ARGS_BASE = [
    "--encoding", "utf-8",
    "--newline",
    "-o", OUTPUT_TEMPLATE,
    "--no-playlist",
    "--remote-components", "ejs:github",
    # 1. Replace Windows-forbidden AND URL-unsafe characters with a dash
    "--replace-in-metadata", "title", r"[\\/:*?\"<>|+@#%&$!~=;,]", "-",
    # 2. Clean up repeated dashes or messy spacing
    "--replace-in-metadata", "title", r"(\s*-\s*)+", " - ",
    # 3. Trim leading or trailing dashes/spaces from the title
    "--replace-in-metadata", "title", r"^[\s-]+|[\s-]+$", "",
    "--windows-filenames",
    "--trim-filenames", "200",
]

# Automatically detect Node.js if Deno is not installed so YouTube JS challenges solve cleanly
if not shutil.which("deno") and shutil.which("node"):
    ARGS_FETCH_ITEMS.extend(["--js-runtimes", "node"])
    ARGS_BASE.extend(["--js-runtimes", "node"])

if FFMPEG_DIR:
    ARGS_BASE.extend(["--ffmpeg-location", FFMPEG_DIR])

# Automatically apply cookies.txt if placed in the script folder
if os.path.exists(COOKIES_FILE):
    ARGS_FETCH_ITEMS.extend(["--cookies", COOKIES_FILE])
    ARGS_BASE.extend(["--cookies", COOKIES_FILE])

# Automatically load native yt-dlp.conf if placed in the script folder
if os.path.exists(YTDLP_CONF_FILE):
    ARGS_FETCH_ITEMS.extend(["--config-locations", YTDLP_CONF_FILE])
    ARGS_BASE.extend(["--config-locations", YTDLP_CONF_FILE])

# [M] Standard merged video + audio (Default when pressing Enter)
ARGS_VIDEO = [
    "--merge-output-format", "mp4",
]

# [V] Video-only stream (no audio track)
ARGS_VIDEO_ONLY = [
    "-f", "bv*",
]

# [VA] Separate video and audio files (skips FFmpeg merging)
ARGS_SEPARATE_VA = [
    "-f", "bv*,ba",
]

# [A] Audio-only extraction
ARGS_AUDIO_BASE = [
    "-x",
    "--audio-quality", "0",
]

# Subtitle arguments
ARGS_SUBS = [
    "--write-subs",
    "--write-auto-subs",
    "--sub-langs", "en.*",
]
