@echo off
REM webxoi (emme.wxo) - Deck Host window
cd /d "%~dp0prod"
python run-in-deck-host.py %*
if errorlevel 1 pause
