---
created: 2025-09-03T08:26:11Z
last_updated: 2025-09-03T08:26:11Z
version: 1.0
author: Claude Code PM System
---

# 项目概览

## 项目简介

**QMT-Web** 是一个独立的业务BI展示前端项目，专门用于分析和可视化来自QMT量化交易项目(D:\qmt-demo3)产生的数据。项目通过现代化的Web技术栈，为量化交易数据提供专业的BI分析界面和决策支持工具。

## 当前开发状态

### 整体进度: 约70% 完成

#### ✅ 已完成模块
- **后端基础架构**: FastAPI框架搭建，API路由结构
- **QMT系统集成**: 数据服务层，QMT模块调用
- **认证系统**: JWT认证，用户管理
- **前端框架**: React + TypeScript项目架构
- **基础组件**: UI组件库集成，基础页面结构
- **部署配置**: 一键启动脚本，环境变量管理

#### 🚧 开发中模块
- **仪表板功能**: 核心数据展示组件
- **数据可视化**: 图表组件和热力图
- **交易数据**: 交易记录查询和分析

#### ⏳ 待开发模块
- **高级分析**: 风险指标，绩效评估
- **数据导出**: 报告生成，数据导出
- **实时更新**: WebSocket推送 (计划中)

## 核心功能特性

### 🏠 实时仪表板
**当前状态**: 🚧 开发中
- 账户资金概览 (总资产、可用资金、持仓市值)
- 今日表现 (当日盈亏、收益率、资金利用率)
- 关键指标 (累计收益、最大回撤、夏普比率)
- 系统状态 (QMT连接状态、市场状态)

**技术实现**: 
- React函数组件 + Hooks
- Ant Design Card组件
- ECharts图表集成
- 定时数据更新

### 💼 持仓分析
**当前状态**: ⏳ 待开发
- 持仓概览和权重分布
- 单只股票盈亏分析
- 行业分布热力图
- 持仓时间分析

**技术实现**:
- 数据表格组件
- 饼图和树图可视化
- 颜色编码盈亏展示

### 📊 交易记录
**当前状态**: 🚧 开发中
- 交易明细查询和筛选
- 策略维度分析
- 交易成本统计
- 时间分布分析

**技术实现**:
- 高级表格组件
- 日期范围选择器
- 数据分页和排序
- 导出功能集成

### 🔥 热力图分析
**当前状态**: ⏳ 待开发
- 365天收益热力图
- 策略表现热力图
- 月度/季度表现对比
- 交互式数据探索

**技术实现**:
- Calendar Heatmap组件
- D3.js集成方案
- 颜色渐变算法
- 工具提示和钻取

### 📈 高级分析
**当前状态**: ⏳ 待开发
- 收益归因分析
- 风险指标计算 (VaR、最大回撤)
- 基准比较分析
- 绩效评估指标

**技术实现**:
- 复杂图表组件
- 数学计算库
- 对比分析算法
- 专业指标展示

## 技术架构概览

### 前端技术栈
```
React 18 + TypeScript
├── UI框架: Ant Design 5.x
├── 图表库: Apache ECharts 5.x
├── 状态管理: Context API + Hooks
├── 路由管理: React Router 6.x
├── HTTP客户端: Axios
└── 构建工具: Create React App / Vite
```

### 后端技术栈
```
Python 3.9 + FastAPI
├── Web框架: FastAPI (异步)
├── 数据库: SQLite
├── 认证: JWT + PassLib
├── 数据处理: Pandas + Pydantic
├── QMT集成: 直接模块调用
└── 部署: Uvicorn + Gunicorn
```

### 数据流架构
```
QMT系统数据源
    ↓ (直接调用)
后端Services层 (数据处理)
    ↓ (RESTful API)
前端Components层 (数据展示)
    ↓ (用户交互)
可视化界面 (用户体验)
```

## 集成方案

### QMT数据集成 (跨项目)
**数据源位置**: D:\qmt-demo3 (独立的QMT量化交易项目)
**集成方式**: 读取QMT项目产生的数据文件和数据库
```python
# 数据访问服务
class QMTDataService:
    def __init__(self):
        # 访问QMT项目的数据库文件
        self.db_path = "D:/qmt-demo3/data/trading_data.db"
        self.data_files_path = "D:/qmt-demo3/exports/"
    
    def get_account_info(self):
        # 从QMT数据库读取账户信息
        return self.read_from_qmt_db("account_info")
    
    def get_positions(self):
        # 从QMT数据文件读取持仓信息
        return self.read_from_qmt_files("positions.csv")
```

**数据访问策略**:
- 数据库读取: 从QMT项目的SQLite数据库读取交易数据
- 文件读取: 读取QMT项目导出的CSV/JSON数据文件
- 定时同步: 定期检查QMT项目数据更新

### 部署方式
**简单启动**：
```bash
# 双击启动.bat文件（推荐）
启动.bat

# 或手动启动
cd backend && python main.py    # 后端服务
cd frontend && npm start        # 前端服务（新终端）
```

**访问方式**：
- Web界面: http://localhost:3000
- 默认登录: admin / admin123

## 数据模型

### 核心数据实体
```python
# 账户信息
class AccountInfo(BaseModel):
    total_asset: float      # 总资产
    available_cash: float   # 可用资金
    position_value: float   # 持仓市值
    profit_loss: float      # 当日盈亏

# 持仓信息
class Position(BaseModel):
    symbol: str            # 股票代码
    name: str              # 股票名称
    quantity: int          # 持仓数量
    avg_price: float       # 均价
    current_price: float   # 现价
    market_value: float    # 市值
    profit_loss: float     # 盈亏

# 交易记录
class Trade(BaseModel):
    trade_id: str          # 交易ID
    symbol: str            # 股票代码
    side: str              # 买卖方向
    quantity: int          # 数量
    price: float           # 成交价
    amount: float          # 成交金额
    commission: float      # 手续费
    trade_time: datetime   # 成交时间
```

## 用户界面设计

### 主要页面结构
```
QMT-Web应用
├── 登录页面 (/login)
├── 主仪表板 (/dashboard)
│   ├── 资金概览卡片
│   ├── 今日表现图表
│   ├── 持仓权重饼图
│   └── 关键指标面板
├── 持仓分析 (/positions)
│   ├── 持仓列表表格
│   ├── 行业分布图
│   └── 盈亏分析图
├── 交易记录 (/trades)
│   ├── 交易筛选器
│   ├── 交易明细表格
│   └── 策略分析图表
├── 分析工具 (/analytics)
│   ├── 热力图组件
│   ├── 收益曲线图
│   └── 风险指标面板
└── 系统设置 (/settings)
    ├── 用户信息管理
    ├── QMT配置设置
    └── 系统偏好设置
```

### 设计原则
- **专业性**: 金融行业标准的颜色方案和指标展示
- **直观性**: 关键信息突出显示，层次分明
- **响应式**: 适配桌面、平板、手机等不同屏幕
- **性能**: 图表渲染优化，数据加载流畅

## 开发环境配置

### 快速启动
```bash
# 1. 环境配置
cp .env.example .env
# 编辑 .env 文件，设置QMT项目路径

# 2. 后端启动
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python main.py

# 3. 前端启动
cd frontend
npm install
npm start

# 4. 访问应用
# Web界面: http://localhost:3000
# API文档: http://localhost:8000/docs
```

### 开发工具推荐
- **IDE**: VS Code + Python Extension + ES7 Snippets
- **API测试**: Postman / Insomnia
- **数据库**: SQLite Browser / DB Browser
- **版本控制**: Git + GitHub Desktop

## 测试策略

### 测试分层
```
┌─────────────────────────────────┐
│        E2E测试 (计划中)          │  Cypress/Playwright
├─────────────────────────────────┤
│        集成测试 (计划中)         │  TestClient + React Testing Library
├─────────────────────────────────┤
│        单元测试 (部分完成)       │  pytest + Jest
└─────────────────────────────────┘
```

### 测试重点
- **QMT集成测试**: 数据获取准确性和稳定性
- **API接口测试**: 请求响应正确性和性能
- **前端组件测试**: UI组件功能和交互
- **数据一致性测试**: 与QMT原始数据对比验证

## 性能优化

### 后端优化
- **异步处理**: FastAPI异步特性，提高并发能力
- **数据缓存**: Redis缓存热点数据 (计划中)
- **数据库索引**: 关键查询字段索引优化
- **接口限流**: 防止过频繁的QMT数据查询

### 前端优化
- **代码分割**: 路由级别的懒加载
- **组件缓存**: React.memo优化重渲染
- **虚拟滚动**: 大数据量表格性能优化
- **图表优化**: ECharts按需加载和渲染优化

## 运维监控

### 监控指标
- **系统可用性**: 服务运行状态监控
- **响应时间**: API响应时间监控
- **错误率**: 异常和错误统计
- **资源使用**: CPU、内存、磁盘使用率

### 日志管理
```python
# 结构化日志配置
import structlog

logger = structlog.get_logger()

# 关键操作日志
logger.info("qmt_data_fetch", symbol="000001", action="get_price")
logger.error("api_error", endpoint="/dashboard", error="connection_timeout")
```

## 后续发展规划

### v1.1 功能规划
- [ ] 实时数据推送 (WebSocket)
- [ ] 移动端适配优化
- [ ] 数据导出功能增强
- [ ] 用户自定义面板

### v1.2 功能规划  
- [ ] 多账户支持
- [ ] 高级分析工具
- [ ] 策略回测功能
- [ ] 告警和通知系统

### 技术演进
- [ ] 微服务架构重构
- [ ] Redis缓存层引入
- [ ] PostgreSQL数据库迁移
- [ ] Kubernetes部署支持