@echo off
rem Copies Nysi-Tweak beside the game and starts its installer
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
rem The older mod that this one replaces
findstr /b /i /c:"~BDM-NEGATIVE-ENERGY/" WeiDU.log >nul 2>nul
if errorlevel 1 goto install
if not exist setup-bdm-negative-energy.exe goto old
echo Removing bdm-negative-energy, which Nysi-Tweak replaces...
setup-bdm-negative-energy.exe --force-uninstall 0 --noautoupdate --no-exit-pause
findstr /b /i /c:"~BDM-NEGATIVE-ENERGY/" WeiDU.log >nul 2>nul
if errorlevel 1 goto install
:old
echo bdm-negative-energy could not be removed: uninstall it first, then start this again.
pause
exit /b 1
:install
xcopy /e /i /y /q "%~dp0extras\nysi-tweak" "nysi-tweak" >nul
copy /y SETUP-BLACKDRAGONMAGIC.exe setup-nysi-tweak.exe >nul
setup-nysi-tweak.exe
