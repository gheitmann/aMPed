@echo off
cd /d C:\OpenCode\aMPed\_mpe64
echo === aMPed === > install.log
MpeInstall.exe "C:\OpenCode\aMPed\dist\aMPed-4.0.4.0-MP139.mpe1" "C:\ProgramData\Team MediaPortal\MediaPortal" "C:\Program Files\Team MediaPortal\MediaPortal" "C:\Windows\Fonts" >> install.log 2>&1
echo === Titanius === >> install.log
MpeInstall.exe "C:\OpenCode\Titanius\dist\TITANIUS-1.8.0.2-MP139.mpe1" "C:\ProgramData\Team MediaPortal\MediaPortal" "C:\Program Files\Team MediaPortal\MediaPortal" "C:\Windows\Fonts" >> install.log 2>&1
echo === fertig === >> install.log
