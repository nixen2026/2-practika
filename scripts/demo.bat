@echo off
setlocal
pushd "%~dp0.."
if /i "%~1"=="local" goto local
if /i "%~1"=="cargo" goto cargo
if /i "%~1"=="errors" goto errors
echo Usage: scripts\demo.bat local^|cargo^|errors
popd
exit /b 2

:local
for %%G in (simple diamond cycle self_loop complex_cycle) do (
    call run.bat --package A --test-mode --repository "repos\%%G.txt" ^
        --output-image "%%G.png" --ascii-tree
    if errorlevel 1 goto failed
)
call run.bat --package X --test-mode --repository repos\disconnected.txt ^
    --output-image disconnected.png --ascii-tree
if errorlevel 1 goto failed
goto finished

:cargo
for %%P in (itoa serde serde_json) do (
    call run.bat --package %%P --output-image "%%P.png" --ascii-tree
    if errorlevel 1 goto failed
)
goto finished

:errors
call run.bat --package "bad name"
call run.bat --package A --repository ftp://example.com
call run.bat --package A --test-mode --repository missing.txt
call run.bat --package A --test-mode maybe
call run.bat --package A --output-image graph.svg
call run.bat --package A --ascii-tree maybe
for %%G in (bad_name bad_format duplicate) do (
    call run.bat --package A --test-mode --repository "repos\%%G.txt"
)

:finished
popd
exit /b 0

:failed
set "status=%errorlevel%"
popd
exit /b %status%
