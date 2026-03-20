@echo off
setlocal EnableDelayedExpansion

set USB=%~d0%~p0
set USB=%USB:~0,-1%

echo ============================================================
echo  RAGnify — Starting...
echo ============================================================
echo.

:: Validate setup
if not exist "%USB%\venv\Scripts\activate.bat" (
    echo [ERROR] Virtual environment not found.
    echo Please run setup.bat first.
    pause
    exit /b 1
)

if not exist "%USB%\ollama\ollama.exe" (
    echo [ERROR] ollama.exe not found at %USB%\ollama\ollama.exe
    echo Please run setup.bat for instructions on downloading Ollama.
    pause
    exit /b 1
)

:: Create required directories
if not exist "%USB%\documents" mkdir "%USB%\documents"
if not exist "%USB%\chroma_db" mkdir "%USB%\chroma_db"
if not exist "%USB%\models" mkdir "%USB%\models"
if not exist "%USB%\whisper-models" mkdir "%USB%\whisper-models"

:: Set environment
set OLLAMA_MODELS=%USB%\models
set OLLAMA_HOST=127.0.0.1:11434
set TESSDATA_PREFIX=%USB%\tesseract
set WHISPER_CACHE=%USB%\whisper-models
set PATH=%USB%\ffmpeg;%USB%\tesseract;%PATH%
set RAGNIFY_ROOT=%USB%

:: Start Ollama
echo Starting Ollama...
start /b "" "%USB%\ollama\ollama.exe" serve

:: Wait for Ollama to be ready
echo Waiting for Ollama to be ready...
:wait_ollama
timeout /t 2 /nobreak >nul
curl -s http://127.0.0.1:11434 >nul 2>&1
if errorlevel 1 goto :wait_ollama
echo [OK] Ollama is ready.

:: Activate venv and start web app
echo.
echo Starting web application...
call "%USB%\venv\Scripts\activate.bat"

start /b "" cmd /c "cd /d "%USB%"&&call "%USB%\venv\Scripts\activate.bat"&&set OLLAMA_MODELS=%OLLAMA_MODELS%&&set OLLAMA_HOST=%OLLAMA_HOST%&&set TESSDATA_PREFIX=%TESSDATA_PREFIX%&&set WHISPER_CACHE=%WHISPER_CACHE%&&set RAGNIFY_ROOT=%USB%&&set PATH=%PATH%&&uvicorn app.main:app --port 8000 --host 127.0.0.1 > "%USB%\app.log" 2>&1"

:: Wait for web app to be ready
echo Waiting for web application to be ready...
:wait_app
timeout /t 2 /nobreak >nul
curl -s http://127.0.0.1:8000 >nul 2>&1
if errorlevel 1 goto :wait_app
echo [OK] Web application is ready.

:: Open browser
echo.
echo Opening browser at http://localhost:8000
start "" http://localhost:8000

echo.
echo ============================================================
echo  RAGnify is running!
echo  Browser: http://localhost:8000
echo  Drop files into the 'documents' folder and click
echo  "Re-index documents" in the browser.
echo  Run stop.bat to shut everything down.
echo ============================================================
echo.
echo Press any key to keep this window open (closing it won't stop RAGnify)...
pause >nul
endlocal
