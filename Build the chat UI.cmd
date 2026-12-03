@echo off
rem Double-click: the chat screen in the UI builder (EGX build mode). Edits save to scenes\chat.eg.
cd /d "%~dp0"
start "" build\egx.exe --build scenes\chat.eg
