@echo off
cd /d "%~dp0"
call .venv\Scripts\activate
pip install pyinstaller
pyinstaller --noconfirm --clean --windowed --name ImageStudio --collect-all basicsr --collect-all torch --collect-all torchvision main.py
echo.
echo EXE output: dist\ImageStudio\
pause
