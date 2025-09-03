---
created: 2025-09-03T08:26:11Z
last_updated: 2025-09-03T08:26:11Z
version: 1.0
author: Claude Code PM System
---

# 技术上下文

## 技术栈概览

### 架构模式
- **架构风格**: 前后端分离的全栈Web应用
- **通信方式**: RESTful API + JSON
- **部署模式**: 一键启动脚本
- **数据流**: QMT系统 → 后端API → 前端界面

## 后端技术栈

### 核心框架
- **Web框架**: FastAPI
  - 高性能异步Web框架
  - 自动API文档生成
  - 类型检查和验证
  - 现代Python特性支持

### 编程语言
- **Python**: 3.9+
  - 异步编程支持 (asyncio)
  - 类型注解 (Type Hints)
  - 现代Python特性

### 数据存储
- **主数据库**: SQLite
  - 轻量级文件数据库
  - 无需独立服务器
  - 适合中小型应用
- **QMT数据源**: 
  - 直接集成QMT项目模块
  - SQLite数据库读取
  - 实时数据接口

### 认证和安全
- **认证方式**: JWT (JSON Web Tokens)
- **会话管理**: Token-based
- **密码加密**: 内置哈希算法
- **CORS支持**: 跨域资源共享

### 数据处理
- **数据序列化**: Pydantic模型
- **异步处理**: FastAPI异步支持
- **数据验证**: 自动模型验证

### 开发依赖 (requirements.txt)
```python
# Web框架
fastapi>=0.68.0
uvicorn[standard]>=0.15.0

# 数据库和ORM
sqlalchemy>=1.4.0
alembic>=1.7.0

# 认证和安全
python-jose[cryptography]
passlib[bcrypt]
python-multipart

# 数据处理
pydantic>=1.8.0
pandas>=1.3.0

# QMT集成 (自定义)
# 直接模块导入，无需额外依赖
```

## 前端技术栈

### 核心框架
- **JavaScript框架**: React 18+
- **编程语言**: TypeScript 4.5+
- **构建工具**: Create React App / Vite

### UI和样式
- **UI组件库**: Ant Design
  - 企业级UI组件
  - 完整的设计语言
  - 丰富的表单和表格组件
- **图表库**: Apache ECharts
  - 专业数据可视化
  - 金融图表支持
  - 高性能渲染
- **样式方案**: CSS-in-JS / CSS Modules

### 状态管理
- **全局状态**: React Context API
- **本地状态**: React Hooks (useState, useEffect)
- **数据获取**: Custom Hooks + Fetch API

### 开发工具
- **包管理器**: npm
- **代码检查**: ESLint + Prettier
- **类型检查**: TypeScript编译器

### 前端依赖 (package.json预期)
```json
{
  "dependencies": {
    "react": "^18.0.0",
    "react-dom": "^18.0.0",
    "typescript": "^4.5.0",
    "antd": "^5.0.0",
    "echarts": "^5.4.0",
    "echarts-for-react": "^3.0.0",
    "axios": "^1.0.0",
    "react-router-dom": "^6.0.0"
  },
  "devDependencies": {
    "@types/react": "^18.0.0",
    "@types/react-dom": "^18.0.0",
    "eslint": "^8.0.0",
    "prettier": "^2.7.0"
  }
}
```

## 外部系统集成

### QMT量化交易系统 (数据源项目)
- **数据源位置**: D:\qmt-demo3 (独立的QMT量化交易项目)
- **集成方式**: 读取QMT项目产生的数据文件和数据库
- **数据来源**: 
  - QMT交易系统产生的SQLite数据库
  - 交易记录、持仓、资金等历史数据文件
  - 实时数据接口 (如果需要)
- **访问方式**: 跨项目数据访问，文件系统读取

### 系统要求
- **操作系统**: Windows (QMT要求)
- **Python版本**: 3.9+
- **Node.js版本**: 16+
- **内存要求**: 最小4GB，推荐8GB+

## 开发环境配置

### 后端开发环境
```bash
# Python虚拟环境
python -m venv venv
venv\Scripts\activate

# 依赖安装
pip install -r requirements.txt

# 开发服务器
uvicorn main:app --reload --port 8000
```

### 前端开发环境
```bash
# 依赖安装
npm install

# 开发服务器
npm start  # 通常运行在port 3000
```

## 生产环境技术

### 部署方式
- **启动脚本**: 启动.bat 一键启动
- **分离启动**: 前端后端独立启动
- **简单配置**: 环境变量驱动

### Web服务器
- **开发环境**: Uvicorn (ASGI服务器)
- **生产环境**: Gunicorn + Uvicorn Workers
- **静态文件**: Nginx (推荐)

### 数据库配置
- **开发**: SQLite本地文件
- **生产**: SQLite + 备份策略
- **数据迁移**: Alembic (如果使用SQLAlchemy)

## 性能和监控

### 性能优化
- **后端**: 异步处理，数据库索引
- **前端**: 代码分割，懒加载
- **缓存策略**: Redis (可选扩展)

### 监控工具
- **日志管理**: Python logging模块
- **错误追踪**: 自定义错误处理
- **性能监控**: 待实现

## 代码质量工具

### 后端质量控制
- **代码格式化**: Black
- **导入排序**: isort
- **代码检查**: flake8 / pylint
- **类型检查**: mypy

### 前端质量控制
- **代码检查**: ESLint
- **格式化**: Prettier
- **类型检查**: TypeScript编译器
- **测试框架**: Jest + React Testing Library

## 版本控制和CI/CD

### 版本控制
- **状态**: 当前无Git仓库
- **推荐**: Git + GitHub/GitLab
- **分支策略**: Git Flow推荐

### CI/CD (计划中)
- **构建**: 自动构建和测试
- **部署**: 自动化部署流程
- **质量门禁**: 代码质量检查

## 安全考虑

### 数据安全
- **敏感信息**: 环境变量存储
- **API安全**: JWT Token认证
- **CORS配置**: 限制跨域访问

### 系统安全
- **依赖扫描**: 安全漏洞检查
- **输入验证**: Pydantic自动验证
- **错误处理**: 避免敏感信息泄露

## 扩展性规划

### 水平扩展
- **微服务**: 服务拆分可能性
- **数据库**: 支持PostgreSQL迁移
- **缓存层**: Redis集成

### 功能扩展
- **实时通信**: WebSocket支持
- **消息队列**: Celery + Redis
- **文件存储**: 云存储集成

## 技术债务评估

### 当前技术债务
- **测试覆盖率**: 需要提升
- **文档完善性**: API文档待完善
- **错误处理**: 需要统一规范
- **日志系统**: 需要结构化改进

### 优先级改进项
1. **高优先级**: 测试框架建立
2. **中优先级**: 日志和监控完善
3. **低优先级**: 性能优化调整