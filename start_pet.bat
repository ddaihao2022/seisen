@echo off
cd /d "%~dp0"
set "PYW=C:\Users\daiyu1\AppData\Local\Programs\Python\Python313\pythonw.exe"
if not exist "%PYW%" set "PYW=pythonw.exe"
start "" "%PYW%" "%~dp0desktop_pet.py"
