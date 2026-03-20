# RAGnify

A fully offline, portable RAG (Retrieval-Augmented Generation) system that runs from a USB stick. Chat with your documents using a local AI — no internet required after setup.

---

## Folder Structure

```
RAGnify/
├── start.bat               # Launch the app
├── setup.bat               # First-time setup
├── stop.bat                # Stop the app
├── requirements.txt        # Python dependencies
├── README.md
├── app/
│   ├── main.py             # FastAPI routes
│   ├── rag.py              # Query pipeline
│   ├── ingest.py           # Document ingestion
│   ├── config.py           # Paths and model config
│   ├── processors/         # File type handlers
│   │   ├── pdf.py
│   │   ├── docx.py
│   │   ├── pptx.py
│   │   ├── xlsx.py
│   │   ├── text.py
│   │   ├── image.py
│   │   ├── audio.py
│   │   └── video.py
│   └── static/
│       └── index.html      # Web UI
│
│   ── The folders below are NOT included in the repository ──
│
├── ollama/                 # Place ollama.exe here (download manually)
├── ffmpeg/                 # Place ffmpeg.exe here (optional, for video)
├── tesseract/              # Place tesseract.exe + tessdata\ here (optional, for images)
├── venv/                   # Created automatically by setup.bat
├── models/                 # Ollama models downloaded by setup.bat (~2.3 GB)
├── whisper-models/         # Whisper model downloaded by setup.bat (~145 MB)
├── chroma_db/              # Vector store, created on first index
└── documents/              # Drop your files here to index them
```

---

## Requirements

- Windows 10 or later
- Python 3.10 or later (must be on PATH — check "Add Python to PATH" during installation)
- ~4 GB free space on the USB for models + dependencies

---

## First-Time Setup

Run this once to install everything:

1. Double-click **`setup.bat`**
2. Wait for it to complete — it will:
   - Create a Python virtual environment
   - Install all dependencies
   - Download the Whisper speech model (~145 MB)
   - Download the AI models via Ollama (~2.3 GB total)

> Setup can take 20–40 minutes depending on your internet speed. The terminal will show progress.

### Manual steps required after setup

**Ollama** must be placed manually before running setup:
- Download: `https://ollama.com/download/ollama-windows-amd64.zip`
- Extract `ollama.exe` to: `RAGnify\ollama\ollama.exe`

**ffmpeg** (for video files — optional):
- Download: `https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip`
- Extract `ffmpeg.exe` to: `RAGnify\ffmpeg\ffmpeg.exe`

**Tesseract OCR** (for image files — optional):
- Download portable zip from: `https://github.com/UB-Mannheim/tesseract/wiki`
- Extract so that `tesseract.exe` and `tessdata\` are inside: `RAGnify\tesseract\`

---

## Starting the App

Every time you want to use RAGnify:

1. Double-click **`start.bat`**
2. Wait for "RAGnify is running!" — a browser window will open automatically at `http://localhost:8000`

> The first launch loads the AI model into memory which takes ~5–10 seconds.

---

## Adding Documents

1. Copy your files into the **`documents\`** folder on the USB
2. In the browser, click **"Re-index documents"** (top right)
3. Wait for the green confirmation message — indexing time depends on file size and type

### Supported file types

| Type | Extensions |
|------|-----------|
| PDF | .pdf |
| Word | .docx |
| PowerPoint | .pptx |
| Excel | .xlsx |
| Text / Markdown | .txt, .md |
| Images (OCR) | .jpg, .jpeg, .png |
| Audio (transcription) | .mp3, .mpeg, .mpg |
| Video (transcription) | .mp4, .avi, .mov, .mkv |

> Image, audio, and video support requires the optional Tesseract and ffmpeg binaries.

---

## Chatting with Your Documents

1. Type your question in the text box at the bottom
2. Press **Enter** or click **Send**
3. The AI will answer based on the content of your indexed documents

> Responses run entirely on your CPU and take **30 seconds to a few minutes** depending on the question length. This is normal — no GPU is required.

**Tips:**
- Ask specific questions rather than vague ones for better results
- If the AI says it doesn't have enough information, try rephrasing or check that the relevant file has been indexed
- Re-index whenever you add, remove, or update documents

---

## Stopping the App

Double-click **`stop.bat`** to shut down Ollama and the web server cleanly.

> Closing the browser does not stop the app. Always use `stop.bat`.

---

## Troubleshooting

**App doesn't start / browser doesn't open**
- Check `app.log` in the RAGnify folder for error details
- Make sure you ran `setup.bat` first
- Make sure `ollama\ollama.exe` exists

**"No documents indexed" after clicking Re-index**
- Confirm your files are in the `documents\` folder
- Check that the file extension is in the supported list above

**Re-index button stays spinning**
- Check `app.log` for errors
- Try stopping and restarting with `stop.bat` / `start.bat`

**Answers seem wrong or incomplete**
- The AI only knows what's in your indexed documents
- Try asking more specific questions
- Make sure the relevant document has been indexed (check the file/chunk count in the top bar)

---

## Storage Budget

| Item | Size |
|------|------|
| AI chat model (qwen2.5:3b) | ~2.0 GB |
| Embedding model (nomic-embed-text) | ~274 MB |
| Whisper transcription model | ~145 MB |
| Python environment + packages | ~600 MB |
| Tesseract + ffmpeg binaries | ~150 MB |
| **Total** | **~3.2 GB** |

Recommended USB size: **16 GB** (leaves ~12 GB for your documents).