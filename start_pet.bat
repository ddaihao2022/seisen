@echo off
cd /d "%~dp0"
set "PYW=C:\Users\daiyu1\.workbuddy\binaries\python\versions\3.13.12\pythonw.exe"
if not exist "%PYW%" set "PYW=pythonw.exe"
start "" "%PYW%" "%~dp0desktop_pet.py"
