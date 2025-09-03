# QMT-Web 开发指南

## 📋 项目架构概述

### 系统架构图
```
┌─────────────────────────────────────────────────────────────┐
│                    QMT-Web 系统架构                          │
├─────────────────────────────────────────────────────────────┤
│  前端 (React + TypeScript)                                  │
│  ├── 用户界面 (Ant Design)                                  │
│  ├── 数据可视化 (ECharts)                                   │
│  └── 状态管理 (Redux Toolkit)                               │
├─────────────────────────────────────────────────────────────┤
│  后端 (FastAPI + Python)                                    │
│  ├── 认证系统 (JWT)                                         │
│  ├── API路由层                                              │
│  ├── 业务逻辑层                                             │
│  └── 数据访问层                                             │
├─────────────────────────────────────────────────────────────┤
│  数据层                                                      │
│  ├── SQLite 数据库                                          │
│  ├── QMT数据集成层                                          │
│  └── 缓存层 (Redis - 可选)                                  │
├─────────────────────────────────────────────────────────────┤
│  外部系统集成                                               │
│  └── QMT量化交易系统 (D:\qmt-demo3)                        │
└─────────────────────────────────────────────────────────────┘
```

### 核心模块说明

#### 1. QMT数据集成层 (`backend/app/services/qmt_data_service.py`)
- **作用**: 复用QMT项目的数据查询能力，避免重复开发
- **集成方式**: 动态导入QMT项目模块
- **核心组件**:
  - `EasyQMTTrader`: QMT交易接口封装
  - `SimpleDataManager`: 实时数据管理
  - `TradeSummaryManager`: 交易汇总管理
  - `CapitalManager`: 资金份额管理

#### 2. API路由层 (`backend/app/api/`)
```
api/
├── auth.py          # 用户认证相关API
├── dashboard.py     # 仪表板数据API  
├── portfolio.py     # 投资组合API
├── trading.py       # 交易相关API
└── sync.py          # 数据同步API
```

#### 3. 前端组件架构 (`frontend/src/`)
```
src/
├── components/      # 可复用组件
├── pages/          # 页面组件
├── hooks/          # 自定义Hook
├── services/       # API服务层
├── store/          # 状态管理
├── types/          # TypeScript类型定义
└── utils/          # 工具函数
```

## 🛠️ 开发环境设置

### 1. 开发工具推荐
- **IDE**: Visual Studio Code
- **插件**: 
  - Python (Microsoft)
  - Pylance
  - ES7+ React/Redux/React-Native snippets
  - TypeScript Hero
  - GitLens

### 2. 环境变量配置

#### 开发环境 (`.env.development`)
```env
# 开发模式配置
DEBUG=true
LOG_LEVEL=DEBUG

# 数据库配置
DATABASE_URL=sqlite:///./data/qmt_web_dev.db

# QMT项目路径
QMT_PROJECT_PATH=D:\qmt-demo3

# API配置
API_HOST=127.0.0.1
API_PORT=8000
CORS_ORIGINS=["http://localhost:3000"]

# JWT配置
SECRET_KEY=dev-secret-key-change-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=1440
```

#### 生产环境 (`.env.production`)
```env
# 生产模式配置
DEBUG=false
LOG_LEVEL=INFO

# 安全配置
SECRET_KEY=${RANDOM_SECRET_KEY}
CORS_ORIGINS=["https://your-domain.com"]

# 数据库配置
DATABASE_URL=sqlite:///./data/qmt_web_prod.db
```

### 3. 代码规范

#### Python代码规范
```python
# 导入顺序
import os
import sys
from typing import List, Dict, Optional

import pandas as pd
from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.user import User


class QMTDataService:
    """QMT数据服务类
    
    该类负责与QMT项目集成，提供数据查询和处理功能。
    """
    
    def __init__(self, qmt_project_path: str = None):
        self.qmt_project_path = qmt_project_path or settings.QMT_PROJECT_PATH
        self._init_qmt_modules()
    
    def get_account_summary(self) -> Dict:
        """获取账户汇总信息
        
        Returns:
            Dict: 账户汇总数据
            
        Raises:
            QMTConnectionError: QMT连接失败时抛出
        """
        try:
            return self._trader.balance()
        except Exception as e:
            logger.error(f"获取账户汇总失败: {e}")
            raise
```

#### TypeScript代码规范
```typescript
// 类型定义
interface AccountSummary {
  totalAssets: number;
  availableBalance: number;
  marketValue: number;
  totalPnL: number;
  totalPnLRatio: number;
  utilizationRate: number;
}

// React组件
interface DashboardProps {
  accountData?: AccountSummary;
  loading?: boolean;
}

const Dashboard: React.FC<DashboardProps> = ({ 
  accountData, 
  loading = false 
}) => {
  const [chartData, setChartData] = useState<ChartData[]>([]);
  
  useEffect(() => {
    if (accountData) {
      setChartData(transformAccountData(accountData));
    }
  }, [accountData]);

  return (
    <div className="dashboard-container">
      {loading ? (
        <Spin size="large" />
      ) : (
        <AccountSummaryCard data={accountData} />
      )}
    </div>
  );
};
```

## 🧪 测试策略

### 1. 后端测试

#### 单元测试示例
```python
# tests/test_qmt_data_service.py
import pytest
from unittest.mock import Mock, patch

from app.services.qmt_data_service import QMTDataService


class TestQMTDataService:
    
    @pytest.fixture
    def qmt_service(self):
        with patch('app.services.qmt_data_service.sys.path'):
            return QMTDataService("D:/test-qmt-path")
    
    def test_get_account_summary_success(self, qmt_service):
        # 模拟QMT trader返回数据
        qmt_service._trader = Mock()
        qmt_service._trader.balance.return_value = {
            'total_asset': 100000,
            'available_balance': 50000
        }
        
        result = qmt_service.get_account_summary()
        
        assert result['total_asset'] == 100000
        assert result['available_balance'] == 50000
    
    def test_get_account_summary_connection_error(self, qmt_service):
        qmt_service._trader = Mock()
        qmt_service._trader.balance.side_effect = Exception("连接失败")
        
        with pytest.raises(Exception):
            qmt_service.get_account_summary()
```

#### API测试
```python
# tests/test_api_dashboard.py
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_dashboard_summary_unauthorized():
    response = client.get("/api/dashboard/summary")
    assert response.status_code == 401

def test_dashboard_summary_authorized():
    # 获取JWT token
    login_response = client.post("/api/auth/login", json={
        "username": "admin",
        "password": "admin123"
    })
    token = login_response.json()["access_token"]
    
    # 测试dashboard API
    headers = {"Authorization": f"Bearer {token}"}
    response = client.get("/api/dashboard/summary", headers=headers)
    
    assert response.status_code == 200
    data = response.json()
    assert "total_assets" in data
    assert "utilization_rate" in data
```

### 2. 前端测试

#### 组件测试
```typescript
// src/components/__tests__/AccountSummaryCard.test.tsx
import { render, screen } from '@testing-library/react';
import AccountSummaryCard from '../AccountSummaryCard';

const mockAccountData = {
  totalAssets: 100000,
  availableBalance: 50000,
  marketValue: 50000,
  totalPnL: 5000,
  totalPnLRatio: 5.26,
  utilizationRate: 50.0
};

describe('AccountSummaryCard', () => {
  test('renders account summary data correctly', () => {
    render(<AccountSummaryCard data={mockAccountData} />);
    
    expect(screen.getByText('总资产')).toBeInTheDocument();
    expect(screen.getByText('¥100,000.00')).toBeInTheDocument();
    expect(screen.getByText('+5.26%')).toBeInTheDocument();
  });

  test('displays loading state when data is null', () => {
    render(<AccountSummaryCard data={null} loading={true} />);
    
    expect(screen.getByTestId('loading-spinner')).toBeInTheDocument();
  });
});
```

#### E2E测试
```typescript
// cypress/integration/dashboard.spec.ts
describe('Dashboard Page', () => {
  beforeEach(() => {
    cy.login('admin', 'admin123');
    cy.visit('/dashboard');
  });

  it('should display account summary', () => {
    cy.get('[data-testid=account-summary-card]').should('be.visible');
    cy.get('[data-testid=total-assets]').should('contain', '¥');
    cy.get('[data-testid=pnl-ratio]').should('contain', '%');
  });

  it('should display capital growth chart', () => {
    cy.get('[data-testid=capital-growth-chart]').should('be.visible');
    cy.get('.echarts-container canvas').should('exist');
  });

  it('should refresh data when sync button clicked', () => {
    cy.intercept('GET', '/api/dashboard/summary').as('getDashboard');
    
    cy.get('[data-testid=sync-button]').click();
    
    cy.wait('@getDashboard');
    cy.get('[data-testid=last-updated]').should('contain', '刚刚');
  });
});
```

## 🚀 部署指南

### 1. Docker部署

#### 开发环境部署
```yaml
# docker-compose.override.yml (自动应用于开发环境)
services:
  qmt-web-backend:
    build:
      target: development
    volumes:
      - ./backend:/app:cached
    environment:
      - DEBUG=true
    command: uvicorn main:app --host 0.0.0.0 --port 8000 --reload

  qmt-web-frontend:
    build:
      target: development
    volumes:
      - ./frontend:/app:cached
      - /app/node_modules
    environment:
      - CHOKIDAR_USEPOLLING=true
```

#### 生产环境部署
```bash
# 构建生产镜像
docker-compose -f docker-compose.yml --profile production build

# 启动生产服务
docker-compose -f docker-compose.yml --profile production up -d

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f qmt-web-backend
docker-compose logs -f qmt-web-frontend
```

### 2. 传统部署

#### 系统服务配置 (Linux)
```ini
# /etc/systemd/system/qmt-web-backend.service
[Unit]
Description=QMT-Web Backend Service
After=network.target

[Service]
Type=simple
User=qmtweb
WorkingDirectory=/opt/qmt-web/backend
Environment=PATH=/opt/qmt-web/backend/venv/bin
Environment=DATABASE_URL=sqlite:////opt/qmt-web/data/qmt_web.db
ExecStart=/opt/qmt-web/backend/venv/bin/gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
```

#### Nginx配置
```nginx
# /etc/nginx/sites-available/qmt-web
server {
    listen 80;
    server_name your-domain.com;

    # 前端静态文件
    location / {
        root /opt/qmt-web/frontend/build;
        try_files $uri $uri/ /index.html;
    }

    # 后端API
    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # WebSocket支持 (如果需要)
    location /ws {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

## 🔧 调试技巧

### 1. 后端调试

#### VS Code调试配置
```json
// .vscode/launch.json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Python: FastAPI",
            "type": "python",
            "request": "launch",
            "program": "${workspaceFolder}/backend/main.py",
            "console": "integratedTerminal",
            "cwd": "${workspaceFolder}/backend",
            "env": {
                "DEBUG": "true"
            },
            "args": []
        }
    ]
}
```

#### 日志调试
```python
import logging
import structlog

# 配置结构化日志
logging.basicConfig(
    format="%(message)s",
    stream=sys.stdout,
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
)

logger = structlog.get_logger()

# 使用日志
logger.info("QMT数据服务初始化", path=self.qmt_project_path)
logger.error("QMT连接失败", error=str(e), retry_count=retry_count)
```

### 2. 前端调试

#### React Developer Tools
```typescript
// 开发环境下启用详细日志
if (process.env.NODE_ENV === 'development') {
  console.log('API Response:', response);
  console.log('Chart Data:', chartData);
}

// 性能监控
import { Profiler } from 'react';

const onRender = (id: string, phase: string, actualDuration: number) => {
  console.log('Component Render:', { id, phase, actualDuration });
};

<Profiler id="Dashboard" onRender={onRender}>
  <Dashboard />
</Profiler>
```

#### 网络请求调试
```typescript
// services/api.ts
import axios from 'axios';

const api = axios.create({
  baseURL: process.env.REACT_APP_API_URL || 'http://localhost:8000',
  timeout: 10000,
});

// 请求拦截器
api.interceptors.request.use(
  (config) => {
    console.log('API Request:', config.method?.toUpperCase(), config.url);
    return config;
  },
  (error) => {
    console.error('Request Error:', error);
    return Promise.reject(error);
  }
);

// 响应拦截器
api.interceptors.response.use(
  (response) => {
    console.log('API Response:', response.status, response.config.url);
    return response;
  },
  (error) => {
    console.error('Response Error:', error.response?.status, error.config?.url);
    return Promise.reject(error);
  }
);
```

## 📊 性能优化

### 1. 后端性能优化

#### 数据库查询优化
```python
from functools import lru_cache
from typing import List
import asyncio

class QMTDataService:
    
    @lru_cache(maxsize=128)
    def get_cached_positions(self) -> List[Dict]:
        """缓存持仓数据，避免频繁查询"""
        return self._trader.position()
    
    async def get_batch_stock_prices(self, stock_codes: List[str]) -> Dict:
        """并发获取多只股票价格"""
        tasks = []
        for code in stock_codes:
            task = asyncio.create_task(self._get_single_price(code))
            tasks.append(task)
        
        results = await asyncio.gather(*tasks)
        return dict(zip(stock_codes, results))
```

#### 异步处理
```python
from fastapi import BackgroundTasks

async def sync_qmt_data_background():
    """后台同步QMT数据"""
    try:
        qmt_service = QMTDataService()
        await qmt_service.sync_all_data()
        logger.info("QMT数据同步完成")
    except Exception as e:
        logger.error(f"QMT数据同步失败: {e}")

@router.post("/sync/trigger")
async def trigger_sync(background_tasks: BackgroundTasks):
    background_tasks.add_task(sync_qmt_data_background)
    return {"message": "数据同步已在后台启动"}
```

### 2. 前端性能优化

#### 组件优化
```typescript
import React, { memo, useMemo, useCallback } from 'react';

// 使用memo避免不必要的重渲染
const AccountSummaryCard = memo<Props>(({ data, onRefresh }) => {
  // 使用useMemo缓存计算结果
  const formattedData = useMemo(() => {
    if (!data) return null;
    return {
      totalAssets: formatCurrency(data.totalAssets),
      pnlRatio: formatPercentage(data.totalPnLRatio),
      // ...其他格式化逻辑
    };
  }, [data]);
  
  // 使用useCallback优化事件处理函数
  const handleRefresh = useCallback(() => {
    onRefresh?.();
  }, [onRefresh]);
  
  return (
    <Card>
      <Statistic title="总资产" value={formattedData?.totalAssets} />
      <Button onClick={handleRefresh}>刷新</Button>
    </Card>
  );
});
```

#### 代码分割
```typescript
// 懒加载页面组件
const Dashboard = lazy(() => import('../pages/Dashboard'));
const Portfolio = lazy(() => import('../pages/Portfolio'));
const Trading = lazy(() => import('../pages/Trading'));

// 路由配置
const App: React.FC = () => {
  return (
    <Suspense fallback={<PageSkeleton />}>
      <Routes>
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/portfolio" element={<Portfolio />} />
        <Route path="/trading" element={<Trading />} />
      </Routes>
    </Suspense>
  );
};
```

## 🔐 安全最佳实践

### 1. 后端安全

#### JWT安全配置
```python
from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm="HS256")
    return encoded_jwt

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)
```

#### API安全中间件
```python
from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware

class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        
        # 安全头设置
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        
        return response

# 请求频率限制
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(429, _rate_limit_exceeded_handler)

@router.post("/auth/login")
@limiter.limit("5/minute")
async def login(request: Request, user_credentials: UserLogin):
    # 登录逻辑
    pass
```

### 2. 前端安全

#### XSS防护
```typescript
// 使用DOMPurify清理用户输入
import DOMPurify from 'dompurify';

const sanitizeHtml = (html: string): string => {
  return DOMPurify.sanitize(html);
};

// 在渲染用户内容时使用
const UserContent: React.FC<{ content: string }> = ({ content }) => {
  return (
    <div 
      dangerouslySetInnerHTML={{ 
        __html: sanitizeHtml(content) 
      }} 
    />
  );
};
```

#### Token安全存储
```typescript
// services/auth.ts
class AuthService {
  private static readonly TOKEN_KEY = 'qmt_web_token';
  
  // 使用httpOnly cookie存储敏感token
  setToken(token: string): void {
    // 开发环境使用localStorage，生产环境使用httpOnly cookie
    if (process.env.NODE_ENV === 'development') {
      localStorage.setItem(AuthService.TOKEN_KEY, token);
    } else {
      // 生产环境应该通过后端设置httpOnly cookie
      document.cookie = `token=${token}; httpOnly; secure; sameSite=strict`;
    }
  }
  
  getToken(): string | null {
    if (process.env.NODE_ENV === 'development') {
      return localStorage.getItem(AuthService.TOKEN_KEY);
    }
    // 生产环境从cookie读取需要后端协助
    return null;
  }
  
  removeToken(): void {
    localStorage.removeItem(AuthService.TOKEN_KEY);
    document.cookie = 'token=; expires=Thu, 01 Jan 1970 00:00:00 UTC; path=/;';
  }
}
```

---

*此开发指南涵盖了QMT-Web项目的完整开发流程，包括架构设计、开发规范、测试策略、部署方案和安全最佳实践。建议开发团队严格按照此指南执行开发工作。*

*最后更新: 2024年8月31日*