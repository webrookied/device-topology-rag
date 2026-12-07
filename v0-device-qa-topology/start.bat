@echo off
chcp 65001 >nul
cd /d "%~dp0"
title V0 Device-QA + Topology launcher

rem ============================================================
rem  One-click launcher: LLM server (:8099) + backend (:8000)
rem  Frontend must be started separately (see RUN.md).
rem  NOTE: keep this file ASCII-only. cmd reads .bat as GBK,
rem        so UTF-8 Chinese text mangles the following line.
rem ============================================================

set VENV=backend\.venv\Scripts\python.exe
set MODEL=models\llm\qwen2.5-3b-instruct-q4_k_m.gguf
if not exist "%MODEL%" set MODEL=models\llm\qwen2.5-3b-instruct-q3_k_m.gguf

rem offline run + single-thread BLAS (no net check, no memory contention)
set HF_HUB_OFFLINE=1
set OPENBLAS_NUM_THREADS=1
set OMP_NUM_THREADS=1
set MKL_NUM_THREADS=1

if not exist "%VENV%" (
  echo [ERROR] venv not found: %VENV%
  echo         create it with uv, then install backend\requirements.txt
  pause
  exit /b 1
)
if not exist "%MODEL%" (
  echo [ERROR] model not found: %MODEL%
  echo         download Qwen2.5-3B-Instruct-GGUF q4_k_m or q3_k_m into models\llm\
  pause
  exit /b 1
)

rem --- warn if ports are already taken ---
netstat -ano | findstr /C:"127.0.0.1:8099" | findstr /C:"LISTENING" >nul && (
  echo [WARN] port 8099 busy - LLM server may already be running
)
netstat -ano | findstr /C:"127.0.0.1:8000" | findstr /C:"LISTENING" >nul && (
  echo [WARN] port 8000 busy - backend may already be running
)

echo Starting LLM server on :8099 ...
start "LLM-Server-8099" cmd /k "%VENV% -m llama_cpp.server --model %MODEL% --host 127.0.0.1 --port 8099 --n_ctx 2048 --n_batch 256 --logits_all False"

echo Starting backend on :8000 (0.0.0.0 so ESP32 on LAN can POST telemetry) ...
start "Backend-8000" cmd /k "%VENV% -m uvicorn main:app --app-dir backend --host 0.0.0.0 --port 8000"

echo.
echo   LLM      http://127.0.0.1:8099/v1/models
echo   Backend  http://127.0.0.1:8000/api/graph
echo   Health   http://127.0.0.1:8000/api/health   ^<- open this to check all layers
echo   Telemetry http://127.0.0.1:8000/api/telemetry ^<- ESP32 reports here (LAN: http://192.168.3.10:8000)
echo.
echo   Frontend (in another terminal):
echo     cd frontend
echo     npm install
echo     npm run dev
echo     then open http://localhost:5173
echo.
echo   Watch logs live:   logs.bat        (or: logs.bat backend / llm / vite)
echo.
echo   Low memory? use: --n_ctx 1024 --n_batch 128 and the q3_k_m model.
echo.
pause
