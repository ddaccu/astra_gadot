@echo off
REM Starts only the game window. Set GODOT if godot is not on PATH.
cd /d "%~dp0"
if "%GODOT%"=="" set GODOT=godot
start "" "%GODOT%" --path "."
