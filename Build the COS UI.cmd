@echo off
rem Double-click: the COS screen in the UI builder (EGX build mode). Edits save to scenes\cos.eg.
cd /d "%~dp0"
start "" build\egx.exe --build scenes\cos.eg
