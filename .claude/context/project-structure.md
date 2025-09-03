---
created: 2025-09-03T08:26:11Z
last_updated: 2025-09-03T08:26:11Z
version: 1.0
author: Claude Code PM System
---

# 项目结构分析

## 整体架构

**项目定位**: QMT-Web是独立的BI展示前端项目，位于 `D:\qmt-web`，用于分析展示来自 `D:\qmt-demo3` QMT量化交易项目的数据。

### 项目根目录结构
```
D:/qmt-web/  (当前BI分析项目)
├── README.md                 # 项目说明文档
├── 启动.bat                  # 一键启动脚本
├── .env.example              # 环境变量模板
├── .env                      # 实际环境变量配置
├── CLAUDE.md                 # Claude Code项目指导文档
├── backend/                  # Python后端服务
├── frontend/                 # React前端应用
├── config/                   # 配置文件目录
├── data/                     # 数据存储目录
├── docs/                     # 项目文档
├── logs/                     # 日志文件目录
├── scripts/                  # 部署和维护脚本
├── .claude/                  # Claude Code相关配置
└── 截图/                     # 项目截图和演示
```

## 后端结构 (Python/FastAPI)

### 目录组织
```
backend/
├── requirements.txt          # Python依赖包
├── main.py                  # FastAPI应用入口点
├── venv/                    # Python虚拟环境
├── app/                     # 核心应用代码
│   ├── __init__.py
│   ├── api/                 # API路由定义
│   │   ├── __init__.py
│   │   ├── auth.py          # 认证相关API
│   │   ├── dashboard.py     # 仪表板API
│   │   └── trading.py       # 交易数据API
│   ├── core/                # 核心配置和工具
│   │   ├── __init__.py
│   │   └── config.py        # 应用配置
│   ├── models/              # 数据模型 (预计)
│   ├── services/            # 业务逻辑服务层
│   │   ├── __init__.py
│   │   ├── qmt_data_service.py      # QMT数据服务
│   │   ├── simple_qmt_service.py    # 简化QMT服务
│   │   └── snapshot_service.py      # 快照服务
│   └── utils/               # 工具函数 (预计)
└── check_asset_data.py      # 资产数据检查脚本
```

### 关键文件说明
- **main.py**: FastAPI应用启动点，配置路由和中间件
- **api/**: RESTful API端点，按功能模块分离
- **services/**: 业务逻辑层，处理QMT系统集成
- **core/config.py**: 集中配置管理

## 前端结构 (React/TypeScript)

### 目录组织
```
frontend/
├── package.json             # npm依赖和脚本
├── package-lock.json        # 锁定版本依赖
├── public/                  # 静态资源
│   ├── index.html
│   └── favicon.ico
└── src/                     # 源代码
    ├── index.tsx            # React应用入口
    ├── App.tsx              # 根组件
    ├── components/          # 可复用组件
    ├── pages/               # 页面组件
    ├── services/            # API调用服务
    ├── hooks/               # 自定义React Hooks
    ├── utils/               # 工具函数
    ├── styles/              # 样式文件
    └── types/               # TypeScript类型定义
```

### 技术栈
- **框架**: React 18+ with TypeScript
- **UI库**: Ant Design
- **图表**: ECharts
- **状态管理**: React Hooks + Context API
- **HTTP客户端**: Axios (推测)

## 配置和数据目录

### config/ 目录
- 应用配置文件
- QMT集成配置
- 环境特定配置

### data/ 目录
- SQLite数据库文件
- 数据备份
- 临时数据文件

### logs/ 目录
- 应用日志
- 错误日志
- 数据同步日志

## 文档和脚本

### docs/ 目录结构
```
docs/
├── API文档
├── 部署指南
├── 开发文档
└── 用户手册
```

### scripts/ 目录
```
scripts/
├── 数据库管理脚本
├── 部署脚本
├── 数据同步脚本
└── 维护工具
```

## 文件命名约定

### Python后端
- **模块文件**: snake_case (如 `qmt_data_service.py`)
- **类名**: PascalCase
- **函数名**: snake_case
- **常量**: UPPER_CASE

### TypeScript前端
- **组件文件**: PascalCase (如 `Dashboard.tsx`)
- **工具文件**: camelCase
- **类型定义**: PascalCase with `.types.ts` 后缀
- **Hook文件**: `use` 前缀 + camelCase

## 模块组织模式

### 后端服务层
```
services/
├── qmt_data_service.py      # QMT系统数据获取
├── simple_qmt_service.py    # 简化的QMT接口
└── snapshot_service.py      # 数据快照管理
```

### API路由分层
```
api/
├── auth.py                  # 用户认证和授权
├── dashboard.py             # 仪表板数据API
└── trading.py               # 交易相关API
```

## 依赖管理

### 后端依赖 (Python)
- **Web框架**: FastAPI
- **数据库**: SQLite with ORM
- **认证**: JWT
- **QMT集成**: 自定义模块

### 前端依赖 (Node.js)
- **框架**: React + TypeScript
- **UI组件**: Ant Design
- **图表库**: ECharts
- **构建工具**: Create React App (推测)

## 部署结构

### 部署配置
- `启动.bat`: 一键启动脚本
- 前后端分离启动
- 环境变量配置

### 环境配置
- `.env.example`: 配置模板
- `.env`: 实际环境变量
- 开发/生产环境分离

## 数据流架构

### 数据来源
1. **QMT系统**: 量化交易数据
2. **本地数据库**: 用户和配置数据
3. **实时数据**: WebSocket推送 (计划中)

### 数据流向
```
QMT系统 → 后端服务 → API → 前端组件 → 用户界面
```

## 扩展性设计

### 模块化设计
- 后端服务层可独立扩展
- 前端组件高度解耦
- API版本化支持

### 配置灵活性
- 环境变量驱动配置
- 运行时配置热更新
- 多环境配置支持

## 维护性特点

### 代码组织
- 按功能模块划分
- 关注点分离明确
- 依赖注入友好

### 文档结构
- README主文档详细
- 代码内注释 (待完善)
- API文档自动生成