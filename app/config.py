import os
from pathlib import Path

# USB root is set by start.bat via RAGNIFY_ROOT env var.
# Fall back to two levels up from this file (app/config.py -> app/ -> root).
_env_root = os.environ.get("RAGNIFY_ROOT")
if _env_root:
    ROOT = Path(_env_root.strip())
else:
    ROOT = Path(__file__).parent.parent

# Core directories
DOCUMENTS_DIR = ROOT / "documents"
CHROMA_DB_DIR = ROOT / "chroma_db"
WHISPER_CACHE_DIR = ROOT / "whisper-models"

# Portable binary paths
TESSERACT_CMD = str(ROOT / "tesseract" / "tesseract.exe")
FFMPEG_CMD = str(ROOT / "ffmpeg" / "ffmpeg.exe")

# Ollama
OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "127.0.0.1:11434").strip()
OLLAMA_BASE_URL = f"http://{OLLAMA_HOST}"
EMBED_MODEL = "nomic-embed-text"
CHAT_MODEL = "qwen2.5:3b"

# ChromaDB
CHROMA_COLLECTION = "ragnify"

# Chunking
CHUNK_SIZE = 200       # tokens (approximate via word count)
CHUNK_OVERLAP = 20

# Retrieval
TOP_K = 3

# Supported extensions
SUPPORTED_EXTENSIONS = {
    ".pdf", ".docx", ".pptx", ".xlsx",
    ".txt", ".md",
    ".jpg", ".jpeg", ".png",
    ".mp3", ".mpeg", ".mpg",
    ".mp4", ".avi", ".mov", ".mkv",
}

# Ensure directories exist at import time
DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)
CHROMA_DB_DIR.mkdir(parents=True, exist_ok=True)
WHISPER_CACHE_DIR.mkdir(parents=True, exist_ok=True)
