@echo off
setlocal EnableDelayedExpansion

set USB=%~d0%~p0
set USB=%USB:~0,-1%

echo ============================================================
echo  RAGnify Setup
echo ============================================================
echo.

:: Check Python 3.10+
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found on PATH.
    echo Please install Python 3.10 or later from https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation.
    pause
    exit /b 1
)

for /f "tokens=2 delims= " %%v in ('python --version 2^>^&1') do set PYVER=%%v
for /f "tokens=1,2 delims=." %%a in ("!PYVER!") do (
    set PYMAJ=%%a
    set PYMIN=%%b
)
if !PYMAJ! LSS 3 (
    echo [ERROR] Python 3.10+ required. Found !PYVER!
    pause
    exit /b 1
)
if !PYMAJ! EQU 3 if !PYMIN! LSS 10 (
    echo [ERROR] Python 3.10+ required. Found !PYVER!
    pause
    exit /b 1
)
echo [OK] Python !PYVER! found.

:: Create venv
if not exist "%USB%\venv\Scripts\activate.bat" (
    echo.
    echo Creating Python virtual environment...
    python -m venv "%USB%\venv"
    if errorlevel 1 (
        echo [ERROR] Failed to create virtual environment.
        pause
        exit /b 1
    )
    echo [OK] Virtual environment created.
) else (
    echo [OK] Virtual environment already exists.
)

:: Install dependencies
echo.
echo Installing Python dependencies (this may take a few minutes)...
call "%USB%\venv\Scripts\activate.bat"
pip install --upgrade pip --quiet
pip install -r "%USB%\requirements.txt"
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies.
    pause
    exit /b 1
)
echo [OK] Dependencies installed.

:: Download Whisper base model
echo.
echo Downloading Whisper base model (~145 MB)...
set WHISPER_CACHE=%USB%\whisper-models
python -c "import os; os.environ['XDG_CACHE_HOME'] = r'%USB%\whisper-models'; import whisper; whisper.load_model('base')"
if errorlevel 1 (
    echo [WARNING] Whisper model download failed. It will be downloaded on first use.
) else (
    echo [OK] Whisper base model downloaded.
)

:: Check for Ollama
echo.
if not exist "%USB%\ollama\ollama.exe" (
    echo [WARNING] ollama.exe not found at %USB%\ollama\ollama.exe
    echo.
    echo Please download the Ollama Windows portable binary:
    echo   https://ollama.com/download/ollama-windows-amd64.zip
    echo Unzip and place ollama.exe in: %USB%\ollama\
    echo.
    echo After placing ollama.exe, re-run this setup script to pull the models.
    goto :binaries_info
)

:: Start Ollama temporarily to pull models
echo Pulling Ollama models (this may take 10-20 minutes depending on connection speed)...
echo   - qwen2.5:3b   (~2.0 GB)
echo   - nomic-embed-text (~274 MB)
echo.

set OLLAMA_MODELS=%USB%\models
set OLLAMA_HOST=127.0.0.1:11434

start /b "" "%USB%\ollama\ollama.exe" serve

:: Wait for Ollama to start
echo Waiting for Ollama to start...
:wait_ollama_setup
timeout /t 2 /nobreak >nul
curl -s http://127.0.0.1:11434 >nul 2>&1
if errorlevel 1 goto :wait_ollama_setup
echo [OK] Ollama is running.

echo.
echo Pulling qwen2.5:3b...
"%USB%\ollama\ollama.exe" pull qwen2.5:3b
if errorlevel 1 (
    echo [WARNING] Failed to pull qwen2.5:3b. Try running this setup again.
) else (
    echo [OK] qwen2.5:3b pulled.
)

echo.
echo Pulling nomic-embed-text...
"%USB%\ollama\ollama.exe" pull nomic-embed-text
if errorlevel 1 (
    echo [WARNING] Failed to pull nomic-embed-text. Try running this setup again.
) else (
    echo [OK] nomic-embed-text pulled.
)

:: Stop Ollama
taskkill /f /im ollama.exe >nul 2>&1

:binaries_info
echo.
echo ============================================================
echo  Portable Binaries (download if not already present)
echo ============================================================
echo.
echo [ffmpeg] — for video audio extraction
echo   Download: https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip
echo   Extract ffmpeg.exe to: %USB%\ffmpeg\ffmpeg.exe
echo.
echo [Tesseract OCR] — for image text extraction
echo   Download: https://github.com/UB-Mannheim/tesseract/wiki
echo   Get the portable zip (not installer), extract to: %USB%\tesseract\
echo   Ensure tesseract.exe and tessdata\ are inside that folder.
echo.
echo ============================================================
echo  Setup Complete!
echo ============================================================
echo.
echo Run start.bat to launch RAGnify.
echo Drop your documents into the 'documents' folder, then click
echo "Re-index documents" in the browser.
echo.
pause
endlocal
