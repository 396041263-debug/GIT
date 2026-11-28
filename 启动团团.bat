@echo off
chcp 65001 >nul
cd /d "%~dp0"
python desktop_pet.py
if errorlevel 1 (
    echo 启动失败，请确认已安装包含 Tkinter 的 Python 3。
    pause
)
