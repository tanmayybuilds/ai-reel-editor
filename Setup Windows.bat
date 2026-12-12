@echo off
rem Double-click to set up AI Reel Editor on Windows 10/11. Safe to run again: finished steps are skipped.
cd /d "%~dp0"
echo AI Reel Editor setup. The first run downloads about 1.3 GB and can take 10 to 30 minutes.
powershell -NoProfile -ExecutionPolicy Bypass -File "setup\install.ps1" %*
if errorlevel 1 goto failed
echo.
echo Testing the tools...
"Tools\vision-venv\Scripts\python.exe" "setup\smoke_test.py"
if errorlevel 1 goto failed
echo.
echo The tools are ready. If "studio.json" or "brand kit" shows as MISSING above, that is normal: your AI agent makes them next.
echo.
echo Last step: open your AI agent (such as Claude Code) in this folder:
echo   %CD%
echo and paste this:
echo.
echo   Read AGENTS.md and finish Part A. The tools are already installed.
echo   Ask me about my style one question at a time, then tell me how to edit my first video.
echo.
if not defined CI pause
exit /b 0

:failed
echo.
echo Setup stopped. The message above says why. Fix that, then run this file again.
echo More help: setup\INSTALL.md
if not defined CI pause
exit /b 1
