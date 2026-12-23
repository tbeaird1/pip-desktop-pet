@echo off
rem Makes Pip.exe that runs on any Windows PC, even without Python.
cd /d "%~dp0"
python -m pip install --quiet pillow pyinstaller
python -m PyInstaller --noconfirm --onefile --windowed --name Pip --icon "assets\icon.ico" --add-data "spritesheet.png;." --add-data "pet.json;." pip_pet.pyw
echo.
echo Done! Pip.exe is in the dist folder.
pause
