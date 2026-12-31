@echo off
rem Launch the local QAForge dashboard with the project virtual environment.
cd /d "%~dp0..\.."
".venv\Scripts\python.exe" -m tools.qa_studio
if errorlevel 1 pause
