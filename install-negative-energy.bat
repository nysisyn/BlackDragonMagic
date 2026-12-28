@echo off
rem Copies the small mod beside the game and starts its installer
cd /d "%~dp0.."
if not exist chitin.key (
  echo The BlackDragonMagic folder must be in the game folder.
  pause
  exit /b 1
)
if not exist SETUP-BLACKDRAGONMAGIC.exe (
  echo SETUP-BLACKDRAGONMAGIC.exe was not found in the game folder.
  pause
  exit /b 1
)
xcopy /e /i /y /q "%~dp0extras\bdm-negative-energy" "bdm-negative-energy" >nul
copy /y SETUP-BLACKDRAGONMAGIC.exe setup-bdm-negative-energy.exe >nul
setup-bdm-negative-energy.exe
