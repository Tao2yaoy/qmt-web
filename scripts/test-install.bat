@echo off
:: QMT-Web 安装测试脚本
:: 验证各种安装方案是否正常工作

echo.
echo ================================================================
echo                   QMT-Web 安装测试工具
echo                  验证环境和依赖安装状态
echo ================================================================
echo.

:: 设置项目根目录
set PROJECT_ROOT=%~dp0..
cd /d "%PROJECT_ROOT%"

set TESTS_PASSED=0
set TESTS_FAILED=0

echo [信息] 项目目录: %CD%
echo.

:: =============================================================================
:: 测试 1: 系统环境检查
:: =============================================================================
echo [测试 1/6] 系统环境检查
echo ================================================================

echo [检查] Python环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo [❌] Python未安装或未添加到PATH
    set /a TESTS_FAILED=%TESTS_FAILED%+1
) else (
    python --version
    echo [✅] Python环境正常
    set /a TESTS_PASSED=%TESTS_PASSED%+1
)

echo [检查] Node.js环境...
node --version >nul 2>&1
if errorlevel 1 (
    echo [❌] Node.js未安装或未添加到PATH
    set /a TESTS_FAILED=%TESTS_FAILED%+1
) else (
    node --version
    echo [✅] Node.js环境正常
    set /a TESTS_PASSED=%TESTS_PASSED%+1
)

echo.

:: =============================================================================
:: 测试 2: QMT项目检查
:: =============================================================================
echo [测试 2/6] QMT项目集成检查
echo ================================================================

if exist "D:\qmt-demo3" (
    echo [✅] 找到QMT项目目录: D:\qmt-demo3
    set /a TESTS_PASSED=%TESTS_PASSED%+1
    
    if exist "D:\qmt-demo3\src" (
        echo [✅] QMT源代码目录存在
    ) else (
        echo [⚠️] QMT源代码目录不存在
    )
    
    if exist "D:\qmt-demo3\config" (
        echo [✅] QMT配置目录存在
    ) else (
        echo [⚠️] QMT配置目录不存在
    )
) else (
    echo [❌] QMT项目目录不存在: D:\qmt-demo3
    echo [提示] 请修改.env文件中的QMT_PROJECT_PATH配置
    set /a TESTS_FAILED=%TESTS_FAILED%+1
)

echo.

:: =============================================================================
:: 测试 3: 依赖文件检查
:: =============================================================================
echo [测试 3/6] 依赖文件检查
echo ================================================================

cd backend

if exist "requirements.txt" (
    echo [✅] 找到requirements.txt
    set /a TESTS_PASSED=%TESTS_PASSED%+1
) else (
    echo [❌] requirements.txt文件不存在
    set /a TESTS_FAILED=%TESTS_FAILED%+1
)

if exist "requirements-minimal.txt" (
    echo [✅] 找到requirements-minimal.txt（推荐）
    set /a TESTS_PASSED=%TESTS_PASSED%+1
) else (
    echo [❌] requirements-minimal.txt文件不存在
    set /a TESTS_FAILED=%TESTS_FAILED%+1
)

echo.

:: =============================================================================
:: 测试 4: 虚拟环境测试
:: =============================================================================
echo [测试 4/6] Python虚拟环境测试
echo ================================================================

if exist "venv" (
    echo [✅] 虚拟环境已存在
    set /a TESTS_PASSED=%TESTS_PASSED%+1
) else (
    echo [信息] 虚拟环境不存在，创建测试环境...
    python -m venv test-venv
    if errorlevel 1 (
        echo [❌] 虚拟环境创建失败
        set /a TESTS_FAILED=%TESTS_FAILED%+1
    ) else (
        echo [✅] 虚拟环境创建成功
        rmdir /s /q test-venv
        set /a TESTS_PASSED=%TESTS_PASSED%+1
    )
)

echo.

:: =============================================================================
:: 测试 5: 依赖安装测试
:: =============================================================================
echo [测试 5/6] 依赖安装测试
echo ================================================================

if exist "venv" (
    echo [测试] 激活虚拟环境并测试关键包导入...
    call venv\Scripts\activate.bat
    
    :: 设置UTF-8编码
    chcp 65001 >nul 2>&1
    set PYTHONIOENCODING=utf-8
    
    python -c "import fastapi; print('FastAPI: OK')" 2>nul
    if errorlevel 1 (
        echo [❌] FastAPI导入失败
        set /a TESTS_FAILED=%TESTS_FAILED%+1
    ) else (
        echo [✅] FastAPI导入成功
        set /a TESTS_PASSED=%TESTS_PASSED%+1
    )
    
    python -c "import pandas; print('Pandas: OK')" 2>nul
    if errorlevel 1 (
        echo [❌] Pandas导入失败
        set /a TESTS_FAILED=%TESTS_FAILED%+1
    ) else (
        echo [✅] Pandas导入成功
        set /a TESTS_PASSED=%TESTS_PASSED%+1
    )
    
    python -c "import sqlalchemy; print('SQLAlchemy: OK')" 2>nul
    if errorlevel 1 (
        echo [❌] SQLAlchemy导入失败
        set /a TESTS_FAILED=%TESTS_FAILED%+1
    ) else (
        echo [✅] SQLAlchemy导入成功
        set /a TESTS_PASSED=%TESTS_PASSED%+1
    )
) else (
    echo [⚠️] 虚拟环境不存在，跳过依赖测试
    echo [提示] 请先运行 scripts\setup.bat 创建环境
)

echo.

:: =============================================================================
:: 测试 6: 配置文件检查
:: =============================================================================
echo [测试 6/6] 配置文件检查
echo ================================================================

cd ..

if exist ".env" (
    echo [✅] 环境配置文件存在
    set /a TESTS_PASSED=%TESTS_PASSED%+1
) else (
    if exist ".env.example" (
        echo [⚠️] 需要创建.env配置文件
        echo [提示] 运行: copy .env.example .env
        set /a TESTS_FAILED=%TESTS_FAILED%+1
    ) else (
        echo [❌] 环境配置模板不存在
        set /a TESTS_FAILED=%TESTS_FAILED%+1
    )
)

if exist "frontend\package.json" (
    echo [✅] 前端配置文件存在
    set /a TESTS_PASSED=%TESTS_PASSED%+1
) else (
    echo [❌] 前端配置文件不存在
    set /a TESTS_FAILED=%TESTS_FAILED%+1
)

echo.

:: =============================================================================
:: 测试结果汇总
:: =============================================================================
echo ================================================================
echo                       测试结果汇总
echo ================================================================
echo.

echo 测试通过: %TESTS_PASSED% 项
echo 测试失败: %TESTS_FAILED% 项

if %TESTS_FAILED% EQU 0 (
    echo.
    echo [🎉] 所有测试通过！环境配置正常
    echo.
    echo 下一步操作：
    echo 1. 确保QMT交易端正常运行
    echo 2. 运行 scripts\start.bat 启动服务
    echo 3. 访问 http://localhost:3000
    echo.
    echo ================================================================
    exit /b 0
) else (
    echo.
    echo [⚠️] 发现 %TESTS_FAILED% 个问题需要解决
    echo.
    echo 建议解决方案：
    if %TESTS_FAILED% GEQ 3 (
        echo 1. 重新运行完整安装: scripts\setup.bat
    )
    echo 2. 查看故障排除指南: docs\TROUBLESHOOTING.md
    echo 3. 运行编码修复工具: scripts\fix-encoding.bat
    echo.
    echo ================================================================
    exit /b 1
)