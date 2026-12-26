@echo off
cd /d "%~dp0"

py -m PyInstaller --noconfirm --onefile --console --distpath dist\windows --name MediaDownloaderText main.py
if errorlevel 1 goto failed

py -m PyInstaller --noconfirm --onefile --windowed --distpath dist\windows --name MediaDownloader gui.py
if errorlevel 1 goto failed

echo Build finished. Files are in dist\windows
echo copying plugins to dist\windows
xcopy /Y /E plugins dist\windows\plugins
if errorlevel 1 goto failed 
pause
exit /b 0

:failed
echo Build failed. See the messages above.
pause
exit /b 1