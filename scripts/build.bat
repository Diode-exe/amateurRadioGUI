@echo off

echo Building the project...
nuitka --standalone --enable-plugin=tk-inter --lto=no .\src\amateurRadioGUI\main.py
echo Build complete.