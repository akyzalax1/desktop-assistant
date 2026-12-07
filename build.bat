@echo off
chcp 65001 >nul
python -m pip install -r requirements-dev.txt
python -m PyInstaller --noconfirm --clean --onefile --windowed ^
    --name Kompanion ^
    --icon assets\icon.ico ^
    --add-data "assets;assets" ^
    --hidden-import pystray._win32 ^
    app.py
pause
