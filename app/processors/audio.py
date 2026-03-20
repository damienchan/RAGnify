import os
from pathlib import Path

from app.config import WHISPER_CACHE_DIR


def extract(path: Path) -> str:
    import whisper

    # Direct Whisper to use the USB cache directory
    os.environ.setdefault("XDG_CACHE_HOME", str(WHISPER_CACHE_DIR))

    model = whisper.load_model("base", download_root=str(WHISPER_CACHE_DIR))
    result = model.transcribe(str(path), fp16=False)
    return result.get("text", "").strip()
