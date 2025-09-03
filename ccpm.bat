@echo off
setlocal EnableDelayedExpansion

:: ========= 配置区（按需改） =========
set "REPO_URL=https://github.com/automazeio/ccpm.git"
set "TARGET_DIR=."
set "BASH=D:\Git\bin\bash.exe"   :: 改成你的 bash 路径
:: ===================================

:: 1. 若 .claude 不存在 → 先克隆
if not exist "%TARGET_DIR%\.claude" (
    echo [ccpm] .claude not found, cloning repository...
    git clone %REPO_URL% %TARGET_DIR%
    if !ERRORLEVEL! NEQ 0 (
        echo [ccpm] Clone failed.
        exit /b 1
    )
    rmdir /s /q .git 2>nul
    rmdir /s /q install 2>nul
    del /q .gitignore 2>nul
)

:: 2. 参数处理
set "CMD=%~1"
if "%CMD%"=="" set "CMD=help"
set "SCRIPT=%TARGET_DIR%\.claude\scripts\pm\%CMD%.sh"

if not exist "%SCRIPT%" (
    echo [ccpm] Unknown command: %CMD%
    echo        Available:
    for %%f in ("%TARGET_DIR%\.claude\scripts\pm\*.sh") do echo   %%~nf
    exit /b 1
)

:: 3. 调用 bash
"%BASH%" "%SCRIPT%" %2 %3 %4 %5 %6 %7 %8 %9
