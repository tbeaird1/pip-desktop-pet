@echo off
cd /d "%~dp0"
python -m pip install --quiet pillow
start "" pythonw pip_pet.pyw
