@echo off
where cl.exe >nul 2>nul
if errorlevel 1 call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvarsarm64.bat" >nul
if "%1"=="mix" goto mix
cl /nologo /EHsc /O2 /std:c++17 /fp:fast engine.cpp

exit /b %errorlevel%
:mix
cl /nologo /EHsc /O2 /std:c++17 /fp:fast mix.cpp

