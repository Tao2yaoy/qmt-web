# QMT-Web 量化交易分析平台

## 📊 项目概述

QMT-Web是一个专业的量化交易数据可视化分析平台，为QMT量化交易系统提供现代化的Web界面。通过复用QMT项目的核心数据查询能力，实现资产、持仓、成交等数据的实时展示和深度分析。

### ✨ 核心特性

- 🔗 **QMT集成**: 直接复用QMT项目的数据查询和交易接口
- 📊 **专业仪表板**: 实时资产状况、持仓分析、收益曲线
- 🔥 **热力图分析**: 365天交易表现热力图，直观展示盈亏分布
- 💰 **交易明细**: 完整的买卖记录、盈亏统计、策略分析
- 🎯 **智能筛选**: 多维度数据筛选和详细报表导出
- 🔐 **安全认证**: 基于JWT的用户认证和权限管理
- 📱 **响应式设计**: 支持桌面、平板、移动端的专业金融UI

## 🏗️ 技术架构

### 架构设计理念
- **数据源**: 直接调用QMT项目的EasyQMTTrader等核心模块
- **后端**: FastAPI + SQLite，提供RESTful API
- **前端**: React + TypeScript + Ant Design + ECharts
- **部署**: 独立部署，通过配置文件连接QMT项目

### 系统架构图
```
QMT-Web独立项目
├── 前端展示层 (React + TS)
├── API服务层 (FastAPI)
├── 数据处理层 (DataProcessor)
└── QMT数据源 (复用qmt-demo3核心模块)
    ├── EasyQMTTrader (交易接口)
    ├── SimpleDataManager (行情数据)
    ├── CapitalManager (资金管理)
    └── TradeSummaryManager (交易汇总)
```

## 📁 项目结构

```
D:/qmt-web/
├── README.md                 # 项目说明文档
├── .env.example              # 环境变量模板
├── backend/                  # 后端API服务
│   ├── requirements.txt      # Python依赖
│   ├── main.py              # FastAPI应用入口
│   ├── app/
│   │   ├── __init__.py
│   │   ├── api/             # API路由
│   │   ├── auth/            # 认证模块
│   │   ├── core/            # 核心配置
│   │   ├── models/          # 数据模型
│   │   ├── services/        # 业务服务层
│   │   └── utils/           # 工具函数
│   └── tests/               # 后端测试
├── frontend/                # 前端React应用
│   ├── package.json
│   ├── public/
│   └── src/
│       ├── components/      # 通用组件
│       ├── pages/           # 页面组件
│       ├── services/        # API调用服务
│       ├── hooks/           # 自定义Hook
│       ├── utils/           # 前端工具
│       └── styles/          # 样式文件
├── docs/                    # 项目文档
├── scripts/                 # 部署和运维脚本
├── config/                  # 配置文件
├── data/                    # 数据存储
└── logs/                    # 日志文件
```

## 🚀 快速开始

### 环境要求
- Python 3.9+
- Node.js 16+
- QMT量化交易系统 (qmt-demo3项目)

### 安装步骤

#### 1. 克隆或下载项目
```bash
# 项目已在 D:/qmt-web 目录
cd D:/qmt-web
```

#### 2. 配置QMT项目路径
```bash
# 复制环境变量模板
copy .env.example .env

# 编辑.env文件，设置QMT项目路径
# QMT_PROJECT_PATH=D:/qmt-demo3
```

#### 3. 安装后端依赖
```bash
cd backend
python -m venv venv
venv\Scripts\activate

# 推荐：使用简化版依赖文件避免编码问题
pip install -r requirements-minimal.txt

# 如果遇到编码错误，请运行：
# ..\scripts\fix-encoding.bat
```

#### 4. 初始化数据库
```bash
python -c "from app.models.database import init_database; init_database()"
```

#### 5. 启动后端服务
```bash
python main.py
# 或使用 uvicorn
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

#### 6. 安装和启动前端
```bash
# 新开终端
cd D:/qmt-web/frontend
npm install
npm start
```

### 访问应用
- **Web界面**: http://localhost:3000
- **API文档**: http://localhost:8000/docs
- **默认登录**: admin / admin123

## 🔗 QMT项目集成

### 数据来源
QMT-Web通过以下方式获取QMT项目数据：

1. **直接模块导入**: 导入qmt-demo3的核心模块
2. **数据库连接**: 读取QMT项目的SQLite数据库
3. **配置复用**: 使用QMT项目的配置文件
4. **实时同步**: 定时同步最新的交易和持仓数据

### 核心数据接口
```python
# 资产数据
trader.balance()          # 当前资金状况
trader.position()         # 持仓信息

# 交易数据  
trader.get_trades()       # 交易记录
trader.get_orders()       # 委托记录

# 汇总数据
summary_manager.get_daily_summary()  # 每日汇总
capital_manager.get_capital_info()   # 资金管理信息
```

## 📊 功能模块

### 1. 📈 实时仪表板
- **资金概览**: 总资产、可用资金、持仓市值
- **今日表现**: 当日盈亏、收益率、资金利用率
- **关键指标**: 累计收益、最大回撤、夏普比率
- **实时状态**: 市场状态、QMT连接状态

### 2. 💰 持仓分析
- **持仓概览**: 当前持仓列表、权重分布
- **盈亏分析**: 浮动盈亏、持仓成本、收益率
- **行业分布**: 持仓行业结构、风险分散度
- **持仓时间**: 持仓天数分析、换手率统计

### 3. 📋 交易记录
- **交易明细**: 完整的买卖记录、价格、数量
- **策略分析**: 不同策略的交易表现对比
- **时间分析**: 交易时间分布、频率统计
- **成本分析**: 手续费、滑点、总成本统计

### 4. 🔥 热力图分析
- **日收益热力图**: 365天每日收益直观展示
- **策略热力图**: 不同策略在不同时期的表现
- **行业热力图**: 各行业的投资表现分析

### 5. 📊 高级分析
- **收益分析**: 收益归因、波动率分析
- **风险指标**: VaR、最大回撤、下行风险
- **基准比较**: 与指数对比、超额收益
- **绩效评估**: 夏普比率、卡玛比率等专业指标

## ⚙️ 配置说明

### 环境变量配置 (.env)
```bash
# QMT项目路径
QMT_PROJECT_PATH=D:/qmt-demo3

# 数据库配置
DATABASE_URL=sqlite:///./qmt_web.db

# JWT配置
SECRET_KEY=your-secret-key-here
ACCESS_TOKEN_EXPIRE_MINUTES=480

# API配置
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=True

# 前端配置
REACT_APP_API_URL=http://localhost:8000
REACT_APP_TITLE=QMT量化交易分析平台
```

### QMT集成配置 (config/qmt_config.json)
```json
{
  "qmt_project_path": "D:/qmt-demo3",
  "qmt_config_path": "D:/qmt-demo3/config/config.json",
  "qmt_database_path": "D:/qmt-demo3/data/trade_data.db",
  "sync_interval_minutes": 5,
  "enable_auto_sync": true,
  "enable_real_time": true
}
```

## 🔧 开发指南

### 后端开发
```bash
cd backend

# 开发模式启动
uvicorn main:app --reload --port 8000

# 运行测试
pytest tests/

# 代码格式化
black app/
isort app/
```

### 前端开发
```bash
cd frontend

# 开发服务器
npm start

# 构建生产版本
npm run build

# 运行测试
npm test

# 代码检查
npm run lint
```

### 数据库管理
```bash
# 查看数据库结构
python -c "from app.models.database import show_tables; show_tables()"

# 数据库迁移
python scripts/migrate_database.py

# 清理测试数据
python scripts/clean_test_data.py
```

## 🚀 部署指南

### 简单启动方式
**最简单**：双击根目录的 `启动.bat` 文件，会自动启动前后端服务

### 手动启动
```bash
# 1. 启动后端服务
cd backend
python main.py

# 2. 启动前端服务（新开终端）
cd frontend
npm start

# 3. 访问 http://localhost:3000
# 默认用户名：admin，密码：admin123
```


## 🔍 API接口文档

启动后端服务后，访问 http://localhost:8000/docs 查看完整的API文档。

### 主要接口分类
- `/auth/*` - 用户认证接口
- `/dashboard/*` - 仪表板数据接口
- `/trading/*` - 交易数据接口
- `/portfolio/*` - 持仓分析接口
- `/analytics/*` - 高级分析接口
- `/sync/*` - 数据同步接口

## 🧪 测试

### 后端测试
```bash
cd backend
pytest tests/ -v --cov=app
```

### 前端测试
```bash
cd frontend
npm test -- --coverage
```

### 集成测试
```bash
# 启动测试环境
python scripts/setup_test_env.py

# 运行端到端测试
npm run test:e2e
```

## 📈 性能监控

### 监控指标
- API响应时间
- 数据同步频率
- 内存使用情况
- 数据库查询性能

### 日志管理
```bash
# 查看应用日志
tail -f logs/app.log

# 查看错误日志
tail -f logs/error.log

# 查看数据同步日志
tail -f logs/sync.log
```

## 🔮 功能路线图

### v1.0 (当前开发中)
- [x] 基础架构和QMT集成
- [x] 用户认证和权限管理
- [ ] 核心仪表板功能
- [ ] 基础交易数据展示
- [ ] 热力图分析

### v1.1 (计划中)
- [ ] 高级分析工具
- [ ] 数据导出功能
- [ ] 实时数据推送
- [ ] 移动端优化

### v1.2 (规划中)
- [ ] 多账户支持
- [ ] 自定义看板
- [ ] 告警和通知
- [ ] 策略回测功能

## 🐛 故障排查

### 常见问题

1. **QMT连接失败**
   - 检查QMT项目路径配置
   - 确认QMT交易端正在运行
   - 验证配置文件路径正确

2. **数据同步异常**
   - 检查数据库文件权限
   - 确认QMT数据库可访问
   - 查看同步日志定位问题

3. **前端白屏**
   - 检查API服务状态
   - 确认代理配置正确
   - 查看浏览器控制台错误

### 获取帮助
- 查看 `logs/` 目录下的详细日志
- 检查 `docs/` 目录下的技术文档
- 使用 `python scripts/health_check.py` 进行系统诊断

---

**QMT-Web v1.0**  
**开发团队**: BMad量化开发组  
**最后更新**: 2025年8月31日

*专业的量化交易可视化分析平台，让数据驱动更好的投资决策。*