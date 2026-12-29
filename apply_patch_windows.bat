@echo off
rem Drag your extracted RomFS folder onto this file, or run: apply_patch_windows.bat "C:\path\to\romfs"
rem Builds the Atmosphere (real Switch) layout. Use apply_patch_emulator.bat for Ryujinx/yuzu-family emulators.
where py >nul 2>nul
if %errorlevel%==0 (py -3 "%~dp0apply_patch.py" %*) else (python "%~dp0apply_patch.py" %*)
pause
