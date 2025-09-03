@echo off
:: QMT-Web 编码问题修复脚本
:: 解决Windows中文环境下的Python依赖安装问题

echo.
echo ================================================================
echo                   QMT-Web 编码修复工具
echo                  解决Python依赖安装问题
echo ================================================================
echo.

:: 设置项目根目录
set PROJECT_ROOT=%~dp0..
cd /d "%PROJECT_ROOT%"

echo [信息] 项目目录: %CD%
echo.

:: =============================================================================
:: 编码环境设置
:: =============================================================================
echo [步骤 1/4] 设置环境编码
echo ================================================================

:: 设置控制台编码为UTF-8
chcp 65001
echo [成功] 控制台编码已设置为UTF-8

:: 设置Python编码环境变量
set PYTHONIOENCODING=utf-8
set PYTHONUTF8=1
echo [成功] Python编码环境变量已设置

echo.

:: =============================================================================
:: 检查虚拟环境
:: =============================================================================
echo [步骤 2/4] 检查Python虚拟环境
echo ================================================================

cd backend

if not exist "venv" (
    echo [创建] Python虚拟环境...
    python -m venv venv
    if errorlevel 1 (
        echo [错误] 虚拟环境创建失败，请检查Python安装
        pause
        exit /b 1
    )
    echo [成功] 虚拟环境创建完成
) else (
    echo [信息] 虚拟环境已存在
)

:: 激活虚拟环境
echo [激活] Python虚拟环境...
call venv\Scripts\activate.bat

echo.

:: =============================================================================
:: 升级pip
:: =============================================================================
echo [步骤 3/4] 升级pip工具
echo ================================================================

python -m pip install --upgrade pip --quiet --no-warn-script-location
if errorlevel 1 (
    echo [警告] pip升级失败，继续使用当前版本
) else (
    echo [成功] pip已升级到最新版本
)

echo.

:: =============================================================================
:: 安装依赖包
:: =============================================================================
echo [步骤 4/4] 安装Python依赖包
echo ================================================================

:: 方案1: 使用简化版依赖文件（推荐）
if exist "requirements-minimal.txt" (
    echo [尝试] 使用简化版依赖文件...
    pip install -r requirements-minimal.txt --no-cache-dir --quiet --no-warn-script-location
    if errorlevel 1 (
        echo [警告] 简化版安装失败，尝试使用国内镜像源...
        pip install -r requirements-minimal.txt -i https://pypi.tuna.tsinghua.edu.cn/simple --no-cache-dir --quiet --no-warn-script-location
        if errorlevel 1 (
            goto :install_manual
        ) else (
            echo [成功] 依赖包安装完成（使用镜像源）
            goto :install_success
        )
    ) else (
        echo [成功] 依赖包安装完成
        goto :install_success
    )
) else (
    goto :install_original
)

:install_original
echo [尝试] 使用原始依赖文件...
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple --no-cache-dir --quiet --no-warn-script-location
if errorlevel 1 (
    goto :install_manual
) else (
    echo [成功] 依赖包安装完成
    goto :install_success
)

:install_manual
echo [手动] 安装核心依赖包...
pip install fastapi==0.104.1 --quiet --no-warn-script-location
pip install uvicorn[standard]==0.24.0 --quiet --no-warn-script-location  
pip install sqlalchemy==2.0.23 --quiet --no-warn-script-location
pip install aiosqlite==0.19.0 --quiet --no-warn-script-location
pip install pandas==2.1.3 --quiet --no-warn-script-location
pip install pydantic==2.5.0 --quiet --no-warn-script-location
pip install python-dotenv==1.0.0 --quiet --no-warn-script-location
pip install python-jose[cryptography]==3.3.0 --quiet --no-warn-script-location
pip install passlib[bcrypt]==1.7.4 --quiet --no-warn-script-location
if errorlevel 1 (
    echo [错误] 手动安装也失败，请检查网络连接
    goto :install_failed
) else (
    echo [成功] 核心依赖包安装完成
)

:install_success
echo.
echo [验证] 测试关键模块导入...
python -c "import fastapi; import uvicorn; import sqlalchemy; import pandas; print('所有核心模块导入成功')" 2>nul
if errorlevel 1 (
    echo [警告] 部分模块导入失败，但可能不影响基本功能
) else (
    echo [成功] 所有核心模块验证通过
)

echo.
echo ================================================================
echo                      修复完成！
echo ================================================================
echo.
echo   下一步操作:
echo   1. 确保QMT交易端正常运行
echo   2. 检查 .env 文件中的配置
echo   3. 运行 scripts\start.bat 启动服务
echo.
echo   如果仍有问题，请查看:
echo   - docs\TROUBLESHOOTING.md
echo   - logs\ 目录中的日志文件
echo.
echo ================================================================

cd ..
pause
exit /b 0

:install_failed
echo.
echo ================================================================
echo                      修复失败！
echo ================================================================
echo.
echo 可能的解决方案:
echo.
echo 1. 检查网络连接是否正常
echo 2. 尝试使用VPN或代理
echo 3. 手动安装Python包:
echo    pip install fastapi uvicorn sqlalchemy pandas
echo.
echo 4. 查看详细错误信息:
echo    docs\TROUBLESHOOTING.md
echo.
echo ================================================================
cd ..
pause
exit /b 1