import os
import subprocess
import tempfile
from pathlib import Path

from app.config import FFMPEG_CMD
from app.processors.audio import extract as extract_audio


def extract(path: Path) -> str:
    # Determine ffmpeg binary: prefer USB copy, fall back to PATH
    ffmpeg = FFMPEG_CMD if os.path.isfile(FFMPEG_CMD) else "ffmpeg"

    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
        tmp_path = Path(tmp.name)

    try:
        subprocess.run(
            [
                ffmpeg, "-y",
                "-i", str(path),
                "-vn",                  # no video
                "-acodec", "libmp3lame",
                "-q:a", "2",
                str(tmp_path),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return extract_audio(tmp_path)
    finally:
        if tmp_path.exists():
            tmp_path.unlink()
