@echo off
echo ============================================================
echo  RAGnify — Stopping...
echo ============================================================
echo.

:: Stop uvicorn (web app)
echo Stopping web application...
for /f "tokens=5" %%p in ('netstat -ano ^| findstr ":8000 " ^| findstr "LISTENING"') do (
    taskkill /PID %%p /F >nul 2>&1
)
echo [OK] Web application stopped.

:: Stop Ollama
echo Stopping Ollama...
taskkill /f /im ollama.exe >nul 2>&1
echo [OK] Ollama stopped.

echo.
echo RAGnify has been shut down.
timeout /t 2 /nobreak >nul
