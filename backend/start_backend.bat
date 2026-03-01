@echo off
echo =======================================
echo KLU RAG Chatbot Backend Setup & Start
echo =======================================
echo.

REM Change to backend directory
cd /d "%~dp0"

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ and try again
    pause
    exit /b 1
)

echo Python found. Installing/updating dependencies...
echo.

REM Install required packages
pip install -r requirements.txt

echo Installing additional required packages...

echo.
echo =======================================
echo Dependencies installed!
echo Starting backend server...
echo =======================================
echo.
echo Server will be available at: http://localhost:5000
echo Press Ctrl+C to stop the server
echo.

REM Start the Flask application
"C:\Users\Vamsi krishna\AppData\Roaming\Python\Python313\Scripts\waitress-serve.exe" --host=0.0.0.0 --port=5000 wsgi:app

pause