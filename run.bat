@echo off
setlocal
chcp 65001 > nul
if defined PR2_PYTHON goto ready

py --version > nul 2>&1
if not errorlevel 1 set "PR2_PYTHON=py"
if defined PR2_PYTHON goto ready

python --version > nul 2>&1
if not errorlevel 1 set "PR2_PYTHON=python"
if defined PR2_PYTHON goto ready

for /d %%D in ("%USERPROFILE%\AppData\Local\Python\pythoncore-*") do (
    if exist "%%~fD\python.exe" set "PR2_PYTHON=%%~fD\python.exe"
)
if defined PR2_PYTHON goto ready
echo Python 3.10+ is required. Set PR2_PYTHON to the interpreter path. 1>&2
exit /b 2

:ready
if /i "%~1"=="test" goto test
"%PR2_PYTHON%" -X utf8 "%~dp0src\main.py" %*
exit /b %errorlevel%

:test
pushd "%~dp0"
"%PR2_PYTHON%" -X utf8 -m unittest discover -s tests -t . -v
set "status=%errorlevel%"
popd
exit /b %status%
