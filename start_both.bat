@echo off
echo ========================================
echo    KLU Chatbot - Starting Servers
echo ========================================
echo.
echo Step 1: Starting Backend Server...
start "Backend Server" /D "E:\RAG PROJECT\backend" cmd /k "start_backend.bat"
echo Backend starting... Waiting 10 seconds
timeout /t 10 /nobreak >nul

echo.
echo Step 2: Opening Frontend in Browser...
start "" "E:\RAG PROJECT\frontend\index.html"

echo.
echo ========================================
echo        SERVERS ARE READY!
echo ========================================
echo Backend:  http://localhost:5000
echo Frontend: HTML file opened directly
echo.
echo Press any key to close this window...
pause >nul