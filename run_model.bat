@echo off
echo ========================================================
echo Starting NSE Stock AI Request...
echo ========================================================
echo.

echo 1. Fixing Windows Emoji Encoding Issues...
set PYTHONIOENCODING=utf-8

echo 2. Activating Virtual Environment...
call C:\Users\DELL\RAG\Scripts\activate.bat

echo 3. Navigating to backend project...
cd C:\Users\DELL\backend

echo 4. Starting the Uvicorn server...
echo.
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

echo.
pause
