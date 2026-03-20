# RAGnify — Portable USB RAG Solution

## Project Overview
RAGnify is a fully self-contained RAG (Retrieval-Augmented Generation) system that lives on a USB stick and runs on any Windows machine with no prior software installation. The user plugs in the USB, double-clicks `start.bat`, and can chat with their documents via a browser at `http://localhost:8000`.

## Architecture
- **LLM**: Ollama running `qwen2.5:3b` (inference) + `nomic-embed-text` (embeddings)
- **Vector Store**: ChromaDB (persistent, stored on USB at `chroma_db/`)
- **Backend**: FastAPI served via uvicorn on port 8000
- **Frontend**: Single plain HTML file with vanilla JS — no build step, no npm
- **Fully offline** after initial setup

## USB Directory Layout
```
RAGnify/
├── start.bat              # Main launcher
├── setup.bat              # First-time setup
├── stop.bat               # Gracefully stops all processes
├── requirements.txt       # Python dependencies
├── CLAUDE.md              # This file
├── ollama/
│   └── ollama.exe         # Portable Ollama binary
├── ffmpeg/
│   └── ffmpeg.exe         # Portable ffmpeg for video audio extraction
├── tesseract/             # Portable Tesseract OCR
│   ├── tesseract.exe
│   └── tessdata/
├── models/                # Ollama model storage (qwen2.5:3b + nomic-embed-text)
├── whisper-models/        # Whisper model cache (base ~145 MB)
├── venv/                  # Python virtualenv (created by setup.bat)
├── app/
│   ├── main.py            # FastAPI routes + server
│   ├── rag.py             # RAG query pipeline
│   ├── ingest.py          # Ingestion orchestrator
│   ├── config.py          # All paths and model config
│   ├── processors/
│   │   ├── pdf.py         # pdfplumber
│   │   ├── docx.py        # python-docx
│   │   ├── pptx.py        # python-pptx
│   │   ├── xlsx.py        # openpyxl
│   │   ├── text.py        # TXT, MD plain read
│   │   ├── image.py       # pytesseract
│   │   ├── audio.py       # openai-whisper
│   │   └── video.py       # ffmpeg → audio.py
│   └── static/
│       └── index.html     # Single-page chat UI
├── chroma_db/             # ChromaDB persistent store (auto-created)
└── documents/             # User drops files here
```

## How to Run
1. **First time only**: Run `setup.bat` — creates venv, installs deps, pulls Ollama models
2. **Every time**: Run `start.bat` — starts Ollama + web server, opens browser

## How Documents Are Ingested
- Drop files into the `documents/` folder
- Click "Re-index documents" in the browser UI (calls `POST /ingest`)
- The ingestion pipeline walks `documents/` recursively, routes each file to the appropriate processor, splits text into ~500-token chunks with 50-token overlap, embeds via `nomic-embed-text`, and stores in ChromaDB
- Already-ingested files (tracked by filename + mtime) are skipped to avoid re-processing

## How Queries Work
1. User question is embedded via `nomic-embed-text`
2. Top-5 most similar chunks retrieved from ChromaDB
3. Prompt built: system instructions + retrieved context + question
4. Response streamed from `qwen2.5:3b` via SSE back to browser

## Supported File Formats
| Extension | Processor | Library |
|-----------|-----------|---------|
| .pdf | processors/pdf.py | pdfplumber |
| .docx | processors/docx.py | python-docx |
| .pptx | processors/pptx.py | python-pptx |
| .xlsx | processors/xlsx.py | openpyxl |
| .txt, .md | processors/text.py | built-in |
| .jpg, .jpeg, .png | processors/image.py | pytesseract |
| .mp3, .mpeg, .mpg (audio) | processors/audio.py | openai-whisper |
| .mp4, .avi, .mov, .mkv (video) | processors/video.py | ffmpeg + whisper |

## Environment Variables (set by start.bat)
| Variable | Value | Purpose |
|----------|-------|---------|
| `OLLAMA_MODELS` | `<USB>\models` | Ollama model storage location |
| `OLLAMA_HOST` | `127.0.0.1:11434` | Ollama API endpoint |
| `TESSDATA_PREFIX` | `<USB>\tesseract` | Tesseract data directory |
| `PATH` | prepended with `ffmpeg\` and `tesseract\` | Portable binary access |
| `WHISPER_CACHE` | `<USB>\whisper-models` | Whisper model cache |

## Ports
- **Ollama**: 11434
- **Web app**: 8000

## Models
- **Inference**: `qwen2.5:3b` (~2 GB)
- **Embeddings**: `nomic-embed-text` (~274 MB)
- **Transcription**: Whisper `base` model (~145 MB)

## Portable Binaries (downloaded once during setup)
- **ollama.exe**: placed in `ollama/` — portable, no installation
- **ffmpeg.exe**: placed in `ffmpeg/` — for extracting audio from video files
- **tesseract.exe** + **tessdata/**: placed in `tesseract/` — OCR for images

## API Routes
| Route | Method | Purpose |
|-------|--------|---------|
| `/` | GET | Serve `static/index.html` |
| `/ingest` | POST | Trigger ingestion of `documents/` |
| `/chat` | POST | Accept `{question}`, return SSE stream |
| `/status` | GET | Return ingest stats (files indexed, chunk count) |

## USB Space Budget
| Item | Size |
|------|------|
| qwen2.5:3b | ~2.0 GB |
| nomic-embed-text | ~274 MB |
| Whisper base | ~145 MB |
| Python venv + packages | ~600 MB |
| Tesseract + ffmpeg | ~150 MB |
| App code + UI | <5 MB |
| **Total** | **~3.2 GB** |

Recommended USB size: **16 GB** (leaves ~12 GB for documents).
