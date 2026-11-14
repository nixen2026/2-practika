@echo off
setlocal
chcp 65001 > nul
if /i "%~1"=="test" goto test
py -X utf8 "%~dp0src\main.py" %*
exit /b %errorlevel%

:test
pushd "%~dp0"
py -X utf8 -m unittest discover -s tests -t . -v
set "status=%errorlevel%"
popd
exit /b %status%
