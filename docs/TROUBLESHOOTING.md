# QMT-Web 故障排除指南

## 🚨 常见安装问题

### 1. Python依赖安装失败 (UnicodeDecodeError)

**问题描述**: 
```
UnicodeDecodeError: 'gbk' codec can't decode byte 0xab in position 14
```

**原因**: Windows中文环境下，pip读取requirements.txt文件时编码问题。

**解决方案**:

#### 方案 A: 使用简化版依赖文件（推荐）
```cmd
cd D:\qmt-web\backend
venv\Scripts\activate.bat
pip install -r requirements-minimal.txt
```

#### 方案 B: 设置环境编码
```cmd
chcp 65001
set PYTHONIOENCODING=utf-8
pip install -r requirements.txt
```

#### 方案 C: 手动安装核心依赖
```cmd
pip install fastapi==0.104.1
pip install uvicorn[standard]==0.24.0
pip install sqlalchemy==2.0.23
pip install aiosqlite==0.19.0
pip install pandas==2.1.3
pip install pydantic==2.5.0
pip install python-dotenv==1.0.0
```

#### 方案 D: 使用国内镜像源
```cmd
pip install -r requirements-minimal.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 2. pip版本过旧警告

**问题描述**:
```
WARNING: You are using pip version 21.1.1; however, version 25.2 is available.
```

**解决方案**:
```cmd
python -m pip install --upgrade pip
```

### 3. 虚拟环境创建失败

**问题描述**:
```
Error: Unable to create virtual environment
```

**解决方案**:

#### 检查Python版本
```cmd
python --version
# 应该显示 Python 3.9.x 或更高版本
```

#### 重新安装Python（如果需要）
1. 从 https://python.org 下载Python 3.9+
2. 安装时勾选 "Add Python to PATH"
3. 重新运行setup.bat

#### 手动创建虚拟环境
```cmd
cd D:\qmt-web\backend
python -m venv venv --clear
venv\Scripts\activate.bat
```

### 4. QMT项目路径问题

**问题描述**:
```
[错误] 未找到QMT项目目录
```

**解决方案**:

#### 检查QMT项目路径
```cmd
dir D:\qmt-demo3
# 应该能看到 src, config, data 等目录
```

#### 修改路径配置
1. 编辑 `.env` 文件
2. 修改 `QMT_PROJECT_PATH` 为实际路径
```env
QMT_PROJECT_PATH=D:/your-actual-qmt-path
```

### 5. 端口占用问题

**问题描述**:
```
Error: Port 8000 already in use
```

**解决方案**:

#### 查找占用进程
```cmd
netstat -ano | findstr :8000
tasklist | findstr <PID>
```

#### 终止占用进程
```cmd
taskkill /PID <PID> /F
```

#### 修改端口
编辑 `.env` 文件:
```env
API_PORT=8001
```

## 🔧 手动安装步骤

如果自动安装脚本失败，可以按以下步骤手动安装：

### 1. 环境检查
```cmd
python --version
node --version
npm --version
```

### 2. 后端安装
```cmd
cd D:\qmt-web\backend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
venv\Scripts\activate.bat

# 升级pip
python -m pip install --upgrade pip

# 安装依赖（使用简化版本）
pip install -r requirements-minimal.txt

# 如果上述失败，使用镜像源
pip install -r requirements-minimal.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 创建环境配置文件
copy ..\\.env.example .env

# 编辑.env文件，确保QMT_PROJECT_PATH正确
notepad .env
```

### 3. 前端安装
```cmd
cd ..\frontend

# 安装依赖
npm install

# 如果失败，清除缓存重试
npm cache clean --force
npm install
```

### 4. 手动启动服务

#### 启动后端
```cmd
cd D:\qmt-web\backend
venv\Scripts\activate.bat
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

#### 启动前端（新终端）
```cmd
cd D:\qmt-web\frontend
npm start
```

## 🐛 运行时问题

### 1. QMT连接失败

**问题检查**:
1. QMT交易端是否正常运行？
2. QMT项目路径是否正确？
3. QMT项目中是否有必要的配置文件？

**解决步骤**:
```cmd
# 检查QMT路径
dir D:\qmt-demo3\src
dir D:\qmt-demo3\config

# 检查Python路径是否能访问QMT模块
cd D:\qmt-web\backend
venv\Scripts\activate.bat
python -c "import sys; sys.path.append('D:/qmt-demo3'); import src.core.trader"
```

### 2. 数据库初始化失败

**解决方案**:
```cmd
cd D:\qmt-web\backend
venv\Scripts\activate.bat

# 手动创建数据目录
mkdir data

# 重新初始化数据库
python -c "from app.core.database import init_database; import asyncio; asyncio.run(init_database())"
```

### 3. 前端访问失败

**检查项目**:
1. 后端服务是否正常运行？
2. 端口是否被占用？
3. 防火墙是否阻止访问？

**测试步骤**:
```cmd
# 测试后端健康检查
curl http://localhost:8000/api/health

# 如果curl不可用，在浏览器访问
# http://localhost:8000/docs
```

## 🔍 调试技巧

### 1. 启用调试日志
编辑 `.env` 文件:
```env
DEBUG=true
LOG_LEVEL=DEBUG
```

### 2. 检查日志文件
```cmd
# 查看后端日志
type logs\qmt-web.log

# 实时查看日志
powershell Get-Content logs\qmt-web.log -Wait
```

### 3. 测试单个组件

#### 测试QMT连接
```python
# test_qmt_connection.py
import sys
sys.path.append('D:/qmt-demo3')

try:
    from src.core.trader import EasyQMTTrader
    trader = EasyQMTTrader()
    trader.connect()
    print("QMT连接成功")
    print(f"账户ID: {trader.account}")
except Exception as e:
    print(f"QMT连接失败: {e}")
```

#### 测试数据库连接
```python
# test_database.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

try:
    engine = create_engine("sqlite:///./data/qmt_web.db")
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    print("数据库连接成功")
    session.close()
except Exception as e:
    print(f"数据库连接失败: {e}")
```

## 🆘 获取帮助

### 1. 收集错误信息
运行以下命令收集系统信息：
```cmd
# 系统信息
systeminfo | findstr /C:"OS Name" /C:"OS Version" /C:"System Type"

# Python环境
python --version
pip --version

# Node.js环境  
node --version
npm --version

# 目录结构
dir D:\qmt-web
dir D:\qmt-demo3
```

### 2. 常见错误日志位置
- 后端错误: `D:\qmt-web\logs\`
- 前端错误: 浏览器开发者工具控制台
- 系统错误: Windows事件查看器

### 3. 恢复到初始状态
如果需要重新开始：
```cmd
# 删除虚拟环境
rmdir /s D:\qmt-web\backend\venv

# 删除node_modules
rmdir /s D:\qmt-web\frontend\node_modules

# 重新运行安装
D:\qmt-web\scripts\setup.bat
```

## 📞 技术支持清单

在寻求帮助时，请提供以下信息：

1. **系统环境**:
   - Windows版本
   - Python版本
   - Node.js版本

2. **错误信息**:
   - 完整的错误堆栈跟踪
   - 错误发生的具体步骤

3. **配置信息**:
   - `.env` 文件内容（隐藏敏感信息）
   - QMT项目路径

4. **日志文件**:
   - 最近的错误日志
   - 系统日志相关条目

---

*此故障排除指南涵盖了QMT-Web项目部署和运行中的常见问题。如果遇到未列出的问题，请按照调试技巧进行排查。*

*最后更新: 2024年8月31日*