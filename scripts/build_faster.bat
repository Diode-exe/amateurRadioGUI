@echo off

echo Setting environment variables...
set "LDFLAGS=/CGTHREADS:8"

echo Building the project...
nuitka --onefile --enable-plugin=tk-inter .\src\amateurRadioGUI\main.py
echo Build complete.