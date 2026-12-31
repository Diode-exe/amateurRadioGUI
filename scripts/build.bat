@echo off

echo Building the project...
nuitka --onefile --enable-plugin=tk-inter .\src\amateurRadioGUI\main.py
echo Build complete.