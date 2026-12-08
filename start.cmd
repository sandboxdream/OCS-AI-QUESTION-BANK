@echo off
setlocal DisableDelayedExpansion
set "PYTHONUTF8=1"
pushd "%~dp0" || exit /b 1

set "OCS_PYTHON=python"
if exist ".venv\Scripts\python.exe" (
    set "OCS_PYTHON=.venv\Scripts\python.exe"
    goto run
)
for %%P in (
    "%USERPROFILE%\.conda\envs\OCSAIQuestionBank"
    "%ProgramData%\anaconda3\envs\OCSAIQuestionBank"
    "%USERPROFILE%\anaconda3\envs\OCSAIQuestionBank"
    "%USERPROFILE%\miniconda3\envs\OCSAIQuestionBank"
) do if exist "%%~P\python.exe" (
    set "OCS_PYTHON=%%~P\python.exe"
    goto run
)

:run
"%OCS_PYTHON%" -m uvicorn main:app --host 127.0.0.1 --port 8001
set "OCS_EXIT=%errorlevel%"
popd
if not "%OCS_EXIT%"=="0" (
    echo.
    echo OCSAIQuestionBank could not start. See the error above and the setup in README.md.
    pause
)
exit /b %OCS_EXIT%
