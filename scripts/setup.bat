@echo off
:: QMT-Web 项目初始化和安装脚本
:: 首次运行此脚本进行完整的项目设置

echo.
echo ================================================================
echo                  QMT-Web 项目初始化脚本
echo                   量化交易分析平台安装器
echo ================================================================
echo.

:: 检查管理员权限(某些操作可能需要)
>nul 2>&1 "%SYSTEMROOT%\system32\cacls.exe" "%SYSTEMROOT%\system32\config\system"
if '%errorlevel%' NEQ '0' (
    echo [提示] 建议以管理员身份运行此脚本
    echo 继续执行可能遇到权限问题...
    echo.
)

:: 设置项目根目录
set PROJECT_ROOT=%~dp0..
cd /d "%PROJECT_ROOT%"

echo [信息] 项目目录: %CD%
echo [信息] 开始初始化项目...
echo.

:: =============================================================================
:: 环境检查
:: =============================================================================
echo [步骤 1/8] 环境依赖检查
echo ================================================================

:: 检查Python
echo [检查] Python 环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] Python 未安装或未添加到PATH
    echo 请从 https://python.org 下载安装 Python 3.9+
    echo 安装时请勾选 "Add Python to PATH"
    pause
    exit /b 1
) else (
    python --version
    echo [成功] Python 环境正常
)

:: 检查Node.js
echo [检查] Node.js 环境...
node --version >nul 2>&1
if errorlevel 1 (
    echo [错误] Node.js 未安装或未添加到PATH  
    echo 请从 https://nodejs.org 下载安装 Node.js 16+
    pause
    exit /b 1
) else (
    node --version
    npm --version
    echo [成功] Node.js 环境正常
)

:: 检查Git (可选)
echo [检查] Git 环境 (可选)...
git --version >nul 2>&1
if errorlevel 1 (
    echo [提示] Git 未安装，版本控制功能将不可用
) else (
    git --version
    echo [成功] Git 环境正常
)

echo.

:: =============================================================================
:: QMT项目检查
:: =============================================================================
echo [步骤 2/8] QMT项目集成检查
echo ================================================================

set QMT_PATH=D:\qmt-demo3
echo [检查] QMT项目路径: %QMT_PATH%

if not exist "%QMT_PATH%" (
    echo [错误] 未找到QMT项目目录
    echo 请确认QMT项目是否在 %QMT_PATH%
    echo 或者您需要修改 .env 文件中的 QMT_PROJECT_PATH 配置
    echo.
    set /p QMT_PATH="请输入QMT项目的实际路径: "
    if not exist "!QMT_PATH!" (
        echo [错误] 指定的路径仍然不存在
        pause
        exit /b 1
    )
)

if exist "%QMT_PATH%\config\config.json" (
    echo [成功] 找到QMT配置文件
) else (
    echo [警告] 未找到QMT配置文件，某些功能可能不可用
)

if exist "%QMT_PATH%\data\trade_data.db" (
    echo [成功] 找到QMT数据库文件
) else (
    echo [警告] 未找到QMT数据库，将在首次运行时创建
)

echo.

:: =============================================================================
:: 目录结构创建
:: =============================================================================
echo [步骤 3/8] 创建项目目录结构
echo ================================================================

echo [创建] 项目目录...

:: 主目录
if not exist "data" mkdir data && echo [OK] data\
if not exist "logs" mkdir logs && echo [OK] logs\
if not exist "config" mkdir config && echo [OK] config\

:: 后端目录
if not exist "backend\app\__init__.py" echo. > "backend\app\__init__.py"
if not exist "backend\app\api\__init__.py" echo. > "backend\app\api\__init__.py"
if not exist "backend\app\auth\__init__.py" echo. > "backend\app\auth\__init__.py" 
if not exist "backend\app\core\__init__.py" echo. > "backend\app\core\__init__.py"
if not exist "backend\app\models\__init__.py" echo. > "backend\app\models\__init__.py"
if not exist "backend\app\services\__init__.py" echo. > "backend\app\services\__init__.py"
if not exist "backend\app\utils\__init__.py" echo. > "backend\app\utils\__init__.py"

echo [成功] 目录结构创建完成

echo.

:: =============================================================================
:: 环境配置
:: =============================================================================
echo [步骤 4/8] 环境配置文件设置
echo ================================================================

if not exist ".env" (
    echo [创建] 环境配置文件...
    copy ".env.example" ".env"
    
    :: 自动更新QMT路径
    if defined QMT_PATH (
        powershell -Command "(Get-Content .env) -replace 'QMT_PROJECT_PATH=.*', 'QMT_PROJECT_PATH=%QMT_PATH%' | Set-Content .env"
        echo [更新] QMT项目路径已设置为: %QMT_PATH%
    )
    
    echo [成功] 环境配置文件创建完成
    echo [提示] 请根据需要修改 .env 文件中的配置
) else (
    echo [信息] 环境配置文件已存在
)

echo.

:: =============================================================================
:: 后端环境设置
:: =============================================================================  
echo [步骤 5/8] Python后端环境设置
echo ================================================================

cd backend

:: 创建虚拟环境
if not exist "venv" (
    echo [创建] Python虚拟环境...
    python -m venv venv
    if errorlevel 1 (
        echo [错误] 虚拟环境创建失败
        pause
        exit /b 1
    )
    echo [成功] 虚拟环境创建完成
) else (
    echo [信息] Python虚拟环境已存在
)

:: 激活虚拟环境
echo [激活] Python虚拟环境...
call venv\Scripts\activate.bat

:: 升级pip
echo [更新] pip版本...
python -m pip install --upgrade pip --quiet

echo [安装] Python依赖包...
echo 这可能需要几分钟时间，请耐心等待...

:: 设置UTF-8编码避免中文注释问题
chcp 65001 >nul 2>&1

:: 尝试安装依赖，优先使用简化版本避免编码问题
pip install -r requirements-minimal.txt --no-cache-dir
if errorlevel 1 (
    echo [警告] 简化版安装失败，尝试使用国内镜像源...
    pip install -r requirements-minimal.txt -i https://pypi.tuna.tsinghua.edu.cn/simple --no-cache-dir
    if errorlevel 1 (
        echo [警告] 尝试使用完整版requirements.txt...
        pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple --no-cache-dir
        if errorlevel 1 (
            echo [错误] Python依赖安装失败
            echo 请检查网络连接或Python环境
            echo 您可以尝试手动安装：
            echo   cd backend
            echo   venv\Scripts\activate.bat
            echo   pip install --upgrade pip
            echo   pip install -r requirements-minimal.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
            pause
            exit /b 1
        )
    )
)
echo [成功] Python依赖安装完成

cd ..

echo.

:: =============================================================================
:: 前端环境设置
:: =============================================================================
echo [步骤 6/8] 前端环境设置
echo ================================================================

cd frontend

:: 检查package.json
if not exist "package.json" (
    echo [创建] 前端项目配置...
    :: 这里可以添加创建基础package.json的逻辑
    echo [警告] package.json 不存在，需要手动创建前端项目
) else (
    echo [信息] 前端项目配置已存在
)

:: 安装前端依赖
if exist "package.json" (
    echo [安装] 前端依赖包...
    echo 这可能需要较长时间，请耐心等待...
    npm install
    if errorlevel 1 (
        echo [错误] 前端依赖安装失败
        echo 请检查网络连接或Node.js环境
        pause
        exit /b 1
    )
    echo [成功] 前端依赖安装完成
)

cd ..

echo.

:: =============================================================================  
:: 数据库初始化
:: =============================================================================
echo [步骤 7/8] 数据库初始化
echo ================================================================

echo [初始化] 数据库结构...
cd backend
call venv\Scripts\activate.bat

:: 初始化数据库
python -c "from app.core.database import init_database; import asyncio; asyncio.run(init_database())" 2>nul
if errorlevel 1 (
    echo [警告] 数据库初始化可能失败，首次启动时会自动创建
) else (
    echo [成功] 数据库初始化完成
)

cd ..

echo.

:: =============================================================================
:: 安装完成
:: =============================================================================
echo [步骤 8/8] 安装完成检查
echo ================================================================

echo [检查] 项目完整性...

:: 检查关键文件
set FILES_OK=1

if not exist "backend\main.py" (
    echo [错误] 缺少后端主文件
    set FILES_OK=0
)

if not exist "backend\requirements.txt" (
    echo [错误] 缺少依赖配置文件
    set FILES_OK=0
)

if not exist ".env" (
    echo [错误] 缺少环境配置文件
    set FILES_OK=0
)

if %FILES_OK%==1 (
    echo [成功] 项目文件检查通过
) else (
    echo [错误] 项目文件不完整，请重新运行安装
    pause
    exit /b 1
)

:: 显示总结信息
echo.
echo ================================================================
echo                    安装完成！
echo ================================================================
echo.
echo   项目目录: %CD%
echo   QMT项目:  %QMT_PATH%
echo   数据目录: %CD%\data
echo   日志目录: %CD%\logs
echo.
echo   下一步操作:
echo   1. 检查并修改 .env 配置文件
echo   2. 确保QMT交易端正常运行
echo   3. 运行 scripts\start.bat 启动应用
echo.
echo   访问地址:
echo   - 后端API: http://localhost:8000
echo   - 前端应用: http://localhost:3000
echo   - API文档: http://localhost:8000/docs
echo.
echo   默认登录: admin / admin123
echo.
echo ================================================================

:: 询问是否立即启动
set /p CHOICE="是否现在启动应用? (Y/N): "
if /i "%CHOICE%"=="Y" (
    echo.
    echo [启动] 正在启动应用...
    call scripts\start.bat
) else (
    echo.
    echo 安装完成！使用 scripts\start.bat 启动应用
    pause
)