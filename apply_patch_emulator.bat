@echo off
rem Drag your extracted RomFS folder onto this file. Builds the emulator mod layout (mods\contents\0100cd3000bdc000\DQHeroes_EN).
where py >nul 2>nul
if %errorlevel%==0 (py -3 "%~dp0apply_patch.py" %* --emulator) else (python "%~dp0apply_patch.py" %* --emulator)
pause
