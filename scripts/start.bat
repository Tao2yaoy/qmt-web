@echo off
:: QMT-Web 启动脚本 (Windows)
:: 用于快速启动开发环境

echo.
echo ================================================================
echo                    QMT-Web 启动脚本
echo                   量化交易分析平台  
echo ================================================================
echo.

:: 检查Python版本
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] Python 未安装或未添加到PATH
    echo 请确保安装了Python 3.9+
    pause
    exit /b 1
)

:: 检查Node.js版本  
node --version >nul 2>&1
if errorlevel 1 (
    echo [错误] Node.js 未安装或未添加到PATH
    echo 请确保安装了Node.js 16+
    pause
    exit /b 1
)

:: 设置项目根目录
set PROJECT_ROOT=%~dp0..
cd /d "%PROJECT_ROOT%"

echo [信息] 项目根目录: %CD%
echo.

:: 检查QMT项目路径
if not exist "D:\qmt-demo3" (
    echo [警告] 未找到QMT项目 (D:\qmt-demo3)
    echo 请确认QMT项目路径正确，或修改 .env 文件
    echo.
)

:: 检查.env文件
if not exist ".env" (
    echo [信息] 创建环境配置文件...
    copy ".env.example" ".env"
    echo 已创建 .env 文件，请根据需要修改配置
    echo.
)

:: 创建必要的目录
echo [信息] 创建项目目录...
if not exist "data" mkdir data
if not exist "logs" mkdir logs
if not exist "config" mkdir config

:: =============================================================================
:: 后端启动
:: =============================================================================
echo [信息] 启动后端服务...
cd backend

:: 检查虚拟环境
if not exist "venv" (
    echo [信息] 创建Python虚拟环境...
    python -m venv venv
    if errorlevel 1 (
        echo [错误] 虚拟环境创建失败
        pause
        exit /b 1
    )
)

:: 激活虚拟环境
echo [信息] 激活虚拟环境...
call venv\Scripts\activate.bat

:: 安装/检查依赖
echo [信息] 检查Python依赖...

:: 设置UTF-8编码
chcp 65001 >nul 2>&1

:: 优先使用简化版依赖文件
if exist "requirements-minimal.txt" (
    pip install -r requirements-minimal.txt --quiet
    if errorlevel 1 (
        echo [警告] 依赖检查失败，尝试使用镜像源...
        pip install -r requirements-minimal.txt -i https://pypi.tuna.tsinghua.edu.cn/simple --quiet
    )
) else (
    pip install -r requirements.txt --quiet
    if errorlevel 1 (
        echo [警告] 依赖检查失败，尝试使用镜像源...
        pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple --quiet
    )
)

:: 初始化数据库
echo [信息] 初始化数据库...
python -c "from app.core.database import init_database; import asyncio; asyncio.run(init_database())"

:: 启动后端服务(后台)
echo [信息] 启动后端API服务 (端口: 8000)...
start "QMT-Web Backend" cmd /k "uvicorn main:app --host 0.0.0.0 --port 8000 --reload"

:: 等待后端启动
echo [信息] 等待后端服务启动...
timeout /t 5 /nobreak >nul

:: =============================================================================
:: 前端启动  
:: =============================================================================
cd ..\frontend

:: 检查前端依赖
if not exist "node_modules" (
    echo [信息] 安装前端依赖 (这可能需要几分钟)...
    npm install
    if errorlevel 1 (
        echo [错误] 前端依赖安装失败
        pause
        exit /b 1
    )
)

:: 启动前端服务(后台)
echo [信息] 启动前端开发服务 (端口: 3000)...
start "QMT-Web Frontend" cmd /k "npm start"

:: =============================================================================
:: 完成
:: =============================================================================
cd ..
echo.
echo ================================================================
echo                      启动完成!
echo ================================================================
echo.
echo   后端API服务: http://localhost:8000
echo   API文档:    http://localhost:8000/docs  
echo   前端应用:   http://localhost:3000
echo   默认登录:   admin / admin123
echo.
echo   按任意键打开前端应用...
echo ================================================================

pause >nul

:: 打开浏览器
start http://localhost:3000

:: 显示服务状态
echo.
echo [信息] 服务状态检查...
echo.

:: 检查后端服务
curl -s http://localhost:8000/api/health >nul 2>&1
if errorlevel 1 (
    echo [警告] 后端服务可能未完全启动，请稍等...
) else (
    echo [成功] 后端服务运行正常
)

:: 检查前端服务
curl -s http://localhost:3000 >nul 2>&1
if errorlevel 1 (
    echo [警告] 前端服务可能未完全启动，请稍等...
) else (
    echo [成功] 前端服务运行正常
)

echo.
echo 如需停止服务，请关闭对应的命令行窗口
echo 或使用 scripts\stop.bat 脚本
echo.
pause