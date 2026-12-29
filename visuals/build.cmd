@echo off
where cl.exe >nul 2>nul
if errorlevel 1 call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvarsarm64.bat" >nul
cl /nologo /EHsc /O2 /std:c++17 /fp:fast bent.cpp d3d11.lib d3dcompiler.lib
