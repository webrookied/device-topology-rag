@echo off
chcp 65001 >nul
cd /d "%~dp0"

rem ============================================================
rem  logs.bat - live log viewer for all three services
rem    logs.bat           -> follow backend + llm + vite (default)
rem    logs.bat all       -> same as above
rem    logs.bat backend   -> backend :8000 only
rem    logs.bat llm       -> llama.cpp :8099 only
rem    logs.bat vite      -> vite dev :5173 only
rem    logs.bat tail      -> print last lines once, do not follow
rem  NOTE: keep this file ASCII-only. Chinese text here breaks
rem        cmd parsing because .bat is read as GBK, not UTF-8.
rem ============================================================

set MODE=%1
if "%MODE%"=="" set MODE=all

if /i "%MODE%"=="tail" goto tail
if /i "%MODE%"=="backend" goto backend
if /i "%MODE%"=="llm" goto llm
if /i "%MODE%"=="vite" goto vite
goto all

:backend
call :watch "LOG-Backend-8000" backend_server.log
goto end

:llm
call :watch "LOG-LLM-8099" llm_server.log
goto end

:vite
call :watch "LOG-Vite-5173" vite_dev.log
goto end

:all
call :watch "LOG-Backend-8000" backend_server.log
call :watch "LOG-LLM-8099" llm_server.log
call :watch "LOG-Vite-5173" vite_dev.log
goto end

:tail
echo.
echo ===== backend_server.log (last 40) =====
powershell -NoProfile -Command "if (Test-Path 'backend_server.log') { Get-Content 'backend_server.log' -Tail 40 -Encoding UTF8 } else { '(missing: backend not started yet)' }"
echo.
echo ===== llm_server.log (last 40) =====
powershell -NoProfile -Command "if (Test-Path 'llm_server.log') { Get-Content 'llm_server.log' -Tail 40 -Encoding UTF8 } else { '(missing: llm not started yet)' }"
echo.
echo ===== vite_dev.log (last 20) =====
powershell -NoProfile -Command "if (Test-Path 'vite_dev.log') { Get-Content 'vite_dev.log' -Tail 20 -Encoding UTF8 } else { '(missing: frontend not started yet)' }"
echo.
goto end

:watch
rem %1 = window title, %2 = log file name
start "%~1" powershell -NoProfile -NoExit -Command "$f='%~2'; if (-not (Test-Path $f)) { New-Item -ItemType File -Path $f -Force | Out-Null }; Write-Host ('=== ' + $f + ' live log, close window to stop ===') -ForegroundColor Cyan; Get-Content $f -Tail 40 -Wait -Encoding UTF8"
exit /b 0

:end
echo Log files (in this folder):
echo   backend_server.log
echo   llm_server.log
echo   vite_dev.log
echo.
pause
