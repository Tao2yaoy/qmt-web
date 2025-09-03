@echo off
echo ========================================
echo    QMT-Web 量化交易数据分析平台
echo ========================================
echo.

echo [1/3] 启动后端服务...
cd /d D:\qmt-web\backend
start "QMT-Web后端" cmd /k "python main.py"

echo [2/3] 等待后端启动...
timeout /t 5 /nobreak >nul

echo [3/3] 启动前端界面...
cd /d D:\qmt-web\frontend
start "QMT-Web前端" cmd /k "npm start"

echo.
echo ========================================
echo 启动完成！请等待浏览器自动打开
echo 
echo 访问地址: http://localhost:3000
echo 默认用户名: admin
echo 默认密码: admin123
echo ========================================
echo.
echo 按任意键关闭此窗口...
pause >nul