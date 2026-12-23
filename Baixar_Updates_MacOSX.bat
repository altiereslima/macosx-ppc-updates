@echo off
setlocal enabledelayedexpansion
chcp 65001 >nul
set PYTHONUTF8=1
cd /d "%~dp0"

set "PY_CMD="
where py >nul 2>&1
if !errorlevel! equ 0 (
    py -3 -c "import sys; raise SystemExit(0 if sys.version_info[0] >= 3 else 1)" >nul 2>&1
    if !errorlevel! equ 0 set "PY_CMD=py -3"
)

if not defined PY_CMD (
    where python >nul 2>&1
    if !errorlevel! equ 0 (
        python -c "import sys; raise SystemExit(0 if sys.version_info[0] >= 3 else 1)" >nul 2>&1
        if !errorlevel! equ 0 set "PY_CMD=python"
    )
)

if not defined PY_CMD (
    echo.
    echo [ERRO] Python 3 nao encontrado neste computador Windows.
    echo Instale o Python 3 em: https://www.python.org/downloads/windows/
    echo ^(Marque a opcao "Add python.exe to PATH" durante a instalacao.^)
    echo.
    pause
    exit /b 1
)

!PY_CMD! "app\baixador_macosx_ppc.py" %*
set "RC=!errorlevel!"
if not "!RC!"=="0" (
    echo.
    echo O baixador encerrou com codigo !RC!.
    pause
    exit /b !RC!
)
exit /b 0
