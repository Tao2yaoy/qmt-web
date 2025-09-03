# QMT-Web 快速开始指南

## 🚀 快速部署（推荐）

### Windows 一键安装

1. **确保系统环境**
   - Python 3.9+ 已安装并添加到PATH
   - Node.js 16+ 已安装并添加到PATH
   - QMT交易端已安装并运行在 `D:\qmt-demo3`

2. **运行安装脚本**
   ```cmd
   cd D:\qmt-web
   scripts\setup.bat
   ```

3. **启动服务**
   ```cmd
   scripts\start.bat
   ```

4. **访问应用**
   - 前端应用: http://localhost:3000
   - 后端API: http://localhost:8000
   - API文档: http://localhost:8000/docs
   - 默认登录: `admin` / `admin123`

## 🛠️ 手动安装

### 1. 环境准备

#### Windows 环境检查
```cmd
# 检查Python版本
python --version

# 检查Node.js版本
node --version
npm --version

# 检查Git（可选）
git --version
```

#### QMT项目检查
确保QMT项目在以下位置：
```
D:\qmt-demo3\
├── src/
├── config/
└── data/
```

### 2. 项目配置

#### 创建环境配置文件
```cmd
copy .env.example .env
```

#### 编辑 `.env` 文件
```env
# QMT项目路径（必须配置）
QMT_PROJECT_PATH=D:\qmt-demo3

# 后端配置
DEBUG=true
API_HOST=0.0.0.0
API_PORT=8000
SECRET_KEY=your-secret-key-here

# 数据库配置
DATABASE_URL=sqlite:///./data/qmt_web.db

# QMT交易端配置
QMT_TRADER_PATH=D:/国金QMT交易端模拟/userdata_mini
QMT_ACCOUNT=55004310

# 其他配置...
```

### 3. 后端安装

```cmd
cd backend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
venv\Scripts\activate.bat

# 升级pip
python -m pip install --upgrade pip

# 安装依赖
pip install -r requirements.txt

# 初始化数据库
python -c "from app.core.database import init_database; import asyncio; asyncio.run(init_database())"
```

### 4. 前端安装

```cmd
cd ..\frontend

# 安装依赖
npm install

# 构建项目（可选）
npm run build
```

### 5. 启动服务

#### 后端启动
```cmd
cd backend
venv\Scripts\activate.bat
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

#### 前端启动（新终端）
```cmd
cd frontend
npm start
```

## 🐳 Docker 部署

### 开发环境
```cmd
# 构建并启动所有服务
docker-compose up --build

# 后台运行
docker-compose up -d
```

### 生产环境
```cmd
# 使用生产配置启动
docker-compose -f docker-compose.yml --profile production up -d
```

## 📊 功能验证

### 1. 访问测试
- 前端应用: http://localhost:3000
- 后端健康检查: http://localhost:8000/api/health
- API文档: http://localhost:8000/docs

### 2. 登录测试
使用默认账户登录：
- 用户名: `admin`
- 密码: `admin123`

### 3. QMT连接测试
在API文档中测试以下接口：
- `/api/sync/connection-status` - 检查QMT连接状态
- `/api/dashboard/summary` - 获取账户汇总信息
- `/api/portfolio/positions` - 获取持仓信息

## 🔧 常见问题

### Q: QMT连接失败
**A:** 检查以下项目：
1. QMT交易端是否正常运行
2. `.env` 文件中的 `QMT_PROJECT_PATH` 路径是否正确
3. QMT项目中的配置文件是否存在

### Q: Python依赖安装失败
**A:** 尝试以下解决方案：
```cmd
# 升级pip
python -m pip install --upgrade pip

# 使用国内镜像源
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### Q: 前端启动失败
**A:** 检查Node.js版本并重新安装依赖：
```cmd
# 删除node_modules
rmdir /s node_modules

# 重新安装
npm install
```

### Q: 端口被占用
**A:** 修改端口配置：
1. 后端端口：修改 `.env` 文件中的 `API_PORT`
2. 前端端口：运行 `set PORT=3001 && npm start`

### Q: 数据库问题
**A:** 重新初始化数据库：
```cmd
cd backend
venv\Scripts\activate.bat
python -c "from app.core.database import init_database; import asyncio; asyncio.run(init_database())"
```

## 📁 目录结构说明

```
D:\qmt-web\
├── backend/                 # FastAPI后端
│   ├── app/                # 应用核心代码
│   ├── main.py             # 后端入口
│   ├── requirements.txt    # Python依赖
│   └── Dockerfile          # 后端Docker配置
├── frontend/               # React前端
│   ├── src/                # 前端源代码
│   ├── package.json        # 前端依赖配置
│   └── Dockerfile          # 前端Docker配置
├── scripts/                # 部署脚本
│   ├── setup.bat           # Windows安装脚本
│   └── start.bat           # Windows启动脚本
├── docs/                   # 文档目录
├── data/                   # 数据存储目录
├── logs/                   # 日志目录
├── config/                 # 配置文件目录
├── .env.example            # 环境变量模板
├── docker-compose.yml      # Docker编排配置
└── README.md               # 项目说明文档
```

## 🎯 下一步

1. 根据实际需求修改 `.env` 配置文件
2. 确保QMT交易端正常运行
3. 运行快速部署脚本或手动安装
4. 访问前端应用并登录测试
5. 根据需要自定义界面和功能

## 📞 技术支持

如遇问题，请检查：
1. `logs/` 目录中的日志文件
2. 终端/命令行中的错误信息
3. 浏览器开发者工具中的错误信息
4. QMT交易端的运行状态

---

*最后更新: 2024年8月31日*