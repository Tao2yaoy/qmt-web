# QMT-Web API 文档

## 📋 API 概述

QMT-Web 提供完整的 RESTful API 接口，支持用户认证、数据查询、实时同步等功能。所有API均返回JSON格式数据，并遵循统一的响应格式。

### 基础信息
- **Base URL**: `http://localhost:8000`
- **API 前缀**: `/api`
- **认证方式**: JWT Bearer Token
- **内容类型**: `application/json`

### 统一响应格式
```json
{
  "success": true,
  "data": {},
  "message": "操作成功",
  "timestamp": "2024-08-31T10:30:00Z"
}
```

### 错误响应格式
```json
{
  "success": false,
  "error": {
    "code": "INVALID_CREDENTIALS",
    "message": "用户名或密码错误",
    "details": {}
  },
  "timestamp": "2024-08-31T10:30:00Z"
}
```

## 🔐 认证接口 (`/api/auth`)

### POST /api/auth/login
用户登录获取访问令牌

**请求参数**:
```json
{
  "username": "admin",
  "password": "admin123"
}
```

**响应示例**:
```json
{
  "success": true,
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "token_type": "bearer",
    "expires_in": 86400,
    "user": {
      "id": 1,
      "username": "admin",
      "role": "admin",
      "created_at": "2024-08-31T10:00:00Z"
    }
  },
  "message": "登录成功"
}
```

**错误响应**:
- `401 Unauthorized`: 用户名或密码错误
- `429 Too Many Requests`: 登录尝试次数过多

### POST /api/auth/logout
用户登出，使令牌失效

**请求头**:
```
Authorization: Bearer <access_token>
```

**响应示例**:
```json
{
  "success": true,
  "message": "登出成功"
}
```

### GET /api/auth/me
获取当前用户信息

**请求头**:
```
Authorization: Bearer <access_token>
```

**响应示例**:
```json
{
  "success": true,
  "data": {
    "id": 1,
    "username": "admin",
    "role": "admin",
    "created_at": "2024-08-31T10:00:00Z",
    "last_login": "2024-08-31T10:30:00Z"
  }
}
```

## 📊 仪表板接口 (`/api/dashboard`)

### GET /api/dashboard/summary
获取账户汇总信息

**请求头**:
```
Authorization: Bearer <access_token>
```

**响应示例**:
```json
{
  "success": true,
  "data": {
    "account_summary": {
      "total_assets": 1000000.00,
      "available_balance": 500000.00,
      "market_value": 500000.00,
      "total_pnl": 50000.00,
      "total_pnl_ratio": 5.26,
      "utilization_rate": 50.0,
      "daily_pnl": 2500.00,
      "daily_pnl_ratio": 0.25,
      "position_count": 10,
      "updated_at": "2024-08-31T10:30:00Z"
    },
    "market_status": {
      "is_trading_day": true,
      "market_status": "trading",
      "session": "continuous_trading",
      "next_session_time": "2024-08-31T15:00:00Z"
    }
  }
}
```

### GET /api/dashboard/capital-growth
获取资金增长曲线数据

**查询参数**:
- `start_date` (可选): 开始日期，格式 YYYY-MM-DD
- `end_date` (可选): 结束日期，格式 YYYY-MM-DD
- `period` (可选): 时间周期，可选值: `1D`, `1W`, `1M`, `3M`, `6M`, `1Y`

**请求示例**:
```
GET /api/dashboard/capital-growth?period=1M
```

**响应示例**:
```json
{
  "success": true,
  "data": {
    "growth_curve": [
      {
        "date": "2024-08-01",
        "total_assets": 950000.00,
        "daily_pnl": 0,
        "cumulative_pnl": 0,
        "pnl_ratio": 0
      },
      {
        "date": "2024-08-02",
        "total_assets": 955000.00,
        "daily_pnl": 5000.00,
        "cumulative_pnl": 5000.00,
        "pnl_ratio": 0.53
      }
    ],
    "statistics": {
      "max_drawdown": -2.5,
      "max_drawdown_period": "2024-08-15 to 2024-08-20",
      "sharpe_ratio": 1.25,
      "win_rate": 65.5,
      "profit_loss_ratio": 1.8
    },
    "period_summary": {
      "start_date": "2024-08-01",
      "end_date": "2024-08-31",
      "total_return": 5.26,
      "volatility": 12.5,
      "trading_days": 22
    }
  }
}
```

### GET /api/dashboard/pnl-heatmap
获取盈亏热力图数据

**查询参数**:
- `year` (可选): 年份，默认当前年份
- `granularity` (可选): 粒度，可选值: `daily`, `weekly`, `monthly`

**响应示例**:
```json
{
  "success": true,
  "data": {
    "heatmap_data": [
      {
        "date": "2024-08-01",
        "pnl_ratio": 0.5,
        "color_intensity": "low",
        "trading_count": 5
      },
      {
        "date": "2024-08-02",
        "pnl_ratio": -1.2,
        "color_intensity": "medium",
        "trading_count": 8
      }
    ],
    "color_scale": {
      "min": -5.0,
      "max": 5.0,
      "colors": ["#d73027", "#f46d43", "#fdae61", "#fee08b", "#d9ef8b", "#a6d96a", "#66bd63", "#1a9850"]
    },
    "statistics": {
      "positive_days": 18,
      "negative_days": 4,
      "neutral_days": 0,
      "win_rate": 81.8
    }
  }
}
```

## 💼 投资组合接口 (`/api/portfolio`)

### GET /api/portfolio/positions
获取当前持仓信息

**查询参数**:
- `page` (可选): 页码，默认 1
- `size` (可选): 每页数量，默认 20
- `sort` (可选): 排序字段，可选值: `market_value`, `pnl`, `pnl_ratio`
- `order` (可选): 排序方向，可选值: `asc`, `desc`

**响应示例**:
```json
{
  "success": true,
  "data": {
    "positions": [
      {
        "stock_code": "000001",
        "stock_name": "平安银行",
        "shares": 1000,
        "avg_price": 12.50,
        "current_price": 13.20,
        "market_value": 13200.00,
        "cost": 12500.00,
        "pnl": 700.00,
        "pnl_ratio": 5.6,
        "weight": 1.32,
        "available_shares": 1000,
        "frozen_shares": 0,
        "updated_at": "2024-08-31T10:30:00Z"
      }
    ],
    "summary": {
      "total_positions": 10,
      "total_market_value": 500000.00,
      "total_cost": 475000.00,
      "total_pnl": 25000.00,
      "total_pnl_ratio": 5.26
    },
    "pagination": {
      "page": 1,
      "size": 20,
      "total": 10,
      "pages": 1
    }
  }
}
```

### GET /api/portfolio/positions/{stock_code}
获取特定股票的持仓详情

**路径参数**:
- `stock_code`: 股票代码，如 "000001"

**响应示例**:
```json
{
  "success": true,
  "data": {
    "position": {
      "stock_code": "000001",
      "stock_name": "平安银行",
      "shares": 1000,
      "avg_price": 12.50,
      "current_price": 13.20,
      "market_value": 13200.00,
      "cost": 12500.00,
      "pnl": 700.00,
      "pnl_ratio": 5.6,
      "available_shares": 1000,
      "frozen_shares": 0
    },
    "transactions": [
      {
        "id": "BUY_000001_20240825_001",
        "type": "buy",
        "shares": 500,
        "price": 12.30,
        "amount": 6150.00,
        "timestamp": "2024-08-25T09:30:00Z"
      },
      {
        "id": "BUY_000001_20240826_001", 
        "type": "buy",
        "shares": 500,
        "price": 12.70,
        "amount": 6350.00,
        "timestamp": "2024-08-26T10:15:00Z"
      }
    ],
    "price_chart": [
      {
        "timestamp": "2024-08-25T09:30:00Z",
        "price": 12.30,
        "volume": 1000000
      }
    ]
  }
}
```

### GET /api/portfolio/sectors
获取行业分布数据

**响应示例**:
```json
{
  "success": true,
  "data": {
    "sectors": [
      {
        "sector": "银行",
        "market_value": 150000.00,
        "weight": 30.0,
        "pnl": 7500.00,
        "pnl_ratio": 5.26,
        "stock_count": 3
      },
      {
        "sector": "科技",
        "market_value": 120000.00,
        "weight": 24.0,
        "pnl": 6000.00,
        "pnl_ratio": 5.26,
        "stock_count": 4
      }
    ],
    "total_sectors": 5,
    "concentration_risk": "low"
  }
}
```

## 💹 交易接口 (`/api/trading`)

### GET /api/trading/records
获取交易记录

**查询参数**:
- `start_date` (可选): 开始日期
- `end_date` (可选): 结束日期
- `stock_code` (可选): 股票代码过滤
- `trade_type` (可选): 交易类型，可选值: `buy`, `sell`
- `page` (可选): 页码
- `size` (可选): 每页数量

**响应示例**:
```json
{
  "success": true,
  "data": {
    "records": [
      {
        "id": "BUY_000001_20240831_001",
        "stock_code": "000001",
        "stock_name": "平安银行",
        "trade_type": "buy",
        "shares": 1000,
        "price": 13.20,
        "amount": 13200.00,
        "commission": 5.28,
        "tax": 0,
        "net_amount": 13205.28,
        "status": "filled",
        "timestamp": "2024-08-31T09:30:00Z",
        "order_id": "20240831001",
        "source": "stock_pool"
      }
    ],
    "summary": {
      "total_trades": 100,
      "total_buy_amount": 500000.00,
      "total_sell_amount": 450000.00,
      "total_commission": 250.00,
      "total_tax": 150.00
    },
    "pagination": {
      "page": 1,
      "size": 20,
      "total": 100,
      "pages": 5
    }
  }
}
```

### GET /api/trading/daily-stocks
获取每日交易股票汇总

**查询参数**:
- `date` (可选): 日期，格式 YYYY-MM-DD，默认当前交易日

**响应示例**:
```json
{
  "success": true,
  "data": {
    "date": "2024-08-31",
    "stocks": [
      {
        "stock_code": "000001",
        "stock_name": "平安银行",
        "buy_amount": 13200.00,
        "sell_amount": 0,
        "net_amount": -13200.00,
        "pnl": 0,
        "pnl_ratio": 0,
        "status": "holding"
      },
      {
        "stock_code": "000002",
        "stock_name": "万科A",
        "buy_amount": 0,
        "sell_amount": 15000.00,
        "net_amount": 15000.00,
        "pnl": 1500.00,
        "pnl_ratio": 11.11,
        "status": "sold"
      }
    ],
    "summary": {
      "total_stocks": 2,
      "total_buy_amount": 13200.00,
      "total_sell_amount": 15000.00,
      "net_pnl": 1500.00,
      "win_count": 1,
      "loss_count": 0,
      "win_rate": 100.0
    }
  }
}
```

### GET /api/trading/stock-lifecycle/{stock_code}
获取股票完整生命周期

**路径参数**:
- `stock_code`: 股票代码

**响应示例**:
```json
{
  "success": true,
  "data": {
    "stock_code": "000001",
    "stock_name": "平安银行",
    "status": "active",
    "buy_records": [
      {
        "trade_id": "BUY_000001_20240825_001",
        "timestamp": "2024-08-25T09:30:00Z",
        "shares": 500,
        "price": 12.30,
        "amount": 6150.00,
        "remaining_shares": 500
      }
    ],
    "sell_records": [],
    "current_position": {
      "total_shares": 500,
      "avg_price": 12.30,
      "current_price": 13.20,
      "market_value": 6600.00,
      "unrealized_pnl": 450.00,
      "unrealized_pnl_ratio": 7.32
    },
    "statistics": {
      "holding_days": 6,
      "total_buy_amount": 6150.00,
      "total_sell_amount": 0,
      "realized_pnl": 0,
      "unrealized_pnl": 450.00,
      "total_return": 7.32
    }
  }
}
```

## 🔄 数据同步接口 (`/api/sync`)

### GET /api/sync/connection-status
检查QMT连接状态

**响应示例**:
```json
{
  "success": true,
  "data": {
    "qmt_connected": true,
    "trader_status": "connected",
    "account_id": "55004310",
    "last_heartbeat": "2024-08-31T10:30:00Z",
    "session_id": "QMT_SESSION_20240831",
    "market_data_status": "normal",
    "trading_available": true
  }
}
```

### POST /api/sync/trigger
触发数据同步

**请求参数** (可选):
```json
{
  "sync_types": ["positions", "trades", "balance"],
  "force_refresh": false
}
```

**响应示例**:
```json
{
  "success": true,
  "data": {
    "sync_id": "SYNC_20240831_001",
    "status": "started",
    "estimated_duration": 30,
    "sync_types": ["positions", "trades", "balance"]
  },
  "message": "数据同步已在后台启动"
}
```

### GET /api/sync/status/{sync_id}
查询同步任务状态

**路径参数**:
- `sync_id`: 同步任务ID

**响应示例**:
```json
{
  "success": true,
  "data": {
    "sync_id": "SYNC_20240831_001",
    "status": "completed",
    "progress": 100,
    "started_at": "2024-08-31T10:30:00Z",
    "completed_at": "2024-08-31T10:30:25Z",
    "duration": 25,
    "results": {
      "positions_synced": 10,
      "trades_synced": 5,
      "balance_updated": true,
      "errors": []
    }
  }
}
```

### GET /api/sync/history
获取同步历史记录

**查询参数**:
- `page` (可选): 页码
- `size` (可选): 每页数量
- `status` (可选): 状态过滤

**响应示例**:
```json
{
  "success": true,
  "data": {
    "history": [
      {
        "sync_id": "SYNC_20240831_001",
        "status": "completed",
        "started_at": "2024-08-31T10:30:00Z",
        "duration": 25,
        "sync_types": ["positions", "trades", "balance"],
        "results_summary": "成功同步10个持仓，5笔交易"
      }
    ],
    "pagination": {
      "page": 1,
      "size": 20,
      "total": 50,
      "pages": 3
    }
  }
}
```

## 📈 市场数据接口 (`/api/market`)

### GET /api/market/prices
获取股票实时价格

**查询参数**:
- `codes`: 股票代码列表，逗号分隔，如 "000001,000002"

**响应示例**:
```json
{
  "success": true,
  "data": {
    "prices": {
      "000001": {
        "current": 13.20,
        "change": 0.15,
        "change_ratio": 1.15,
        "volume": 5420000,
        "turnover": 71424000.00,
        "timestamp": "2024-08-31T10:30:00Z"
      },
      "000002": {
        "current": 28.50,
        "change": -0.30,
        "change_ratio": -1.04,
        "volume": 2180000,
        "turnover": 62130000.00,
        "timestamp": "2024-08-31T10:30:00Z"
      }
    },
    "market_status": "trading",
    "updated_at": "2024-08-31T10:30:00Z"
  }
}
```

### GET /api/market/trading-calendar
获取交易日历信息

**查询参数**:
- `start_date` (可选): 开始日期
- `end_date` (可选): 结束日期

**响应示例**:
```json
{
  "success": true,
  "data": {
    "trading_days": [
      {
        "date": "2024-08-30",
        "is_trading_day": true,
        "session_times": {
          "morning_start": "09:30:00",
          "morning_end": "11:30:00",
          "afternoon_start": "13:00:00",
          "afternoon_end": "15:00:00"
        }
      },
      {
        "date": "2024-08-31",
        "is_trading_day": false,
        "reason": "周末"
      }
    ],
    "current_status": {
      "date": "2024-08-31",
      "is_trading_day": false,
      "next_trading_day": "2024-09-02"
    }
  }
}
```

## 🚨 错误码说明

### 认证相关错误
- `AUTH_001`: 缺少认证令牌
- `AUTH_002`: 令牌已过期
- `AUTH_003`: 令牌无效
- `AUTH_004`: 用户名或密码错误
- `AUTH_005`: 账户已被锁定

### 业务逻辑错误
- `BUSINESS_001`: QMT连接失败
- `BUSINESS_002`: 账户信息获取失败
- `BUSINESS_003`: 持仓信息获取失败
- `BUSINESS_004`: 交易记录获取失败
- `BUSINESS_005`: 数据同步失败

### 系统错误
- `SYSTEM_001`: 数据库连接失败
- `SYSTEM_002`: 服务不可用
- `SYSTEM_003`: 请求参数错误
- `SYSTEM_004`: 资源不存在
- `SYSTEM_005`: 内部服务器错误

## 📊 API 使用示例

### JavaScript/TypeScript 示例

```typescript
// API客户端配置
const API_BASE_URL = 'http://localhost:8000/api';

class QMTWebAPI {
  private token: string | null = null;

  // 登录
  async login(username: string, password: string) {
    const response = await fetch(`${API_BASE_URL}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, password })
    });
    
    const result = await response.json();
    if (result.success) {
      this.token = result.data.access_token;
    }
    return result;
  }

  // 获取仪表板数据
  async getDashboardSummary() {
    const response = await fetch(`${API_BASE_URL}/dashboard/summary`, {
      headers: {
        'Authorization': `Bearer ${this.token}`,
        'Content-Type': 'application/json'
      }
    });
    return await response.json();
  }

  // 获取持仓信息
  async getPositions(page: number = 1, size: number = 20) {
    const response = await fetch(
      `${API_BASE_URL}/portfolio/positions?page=${page}&size=${size}`,
      {
        headers: {
          'Authorization': `Bearer ${this.token}`,
          'Content-Type': 'application/json'
        }
      }
    );
    return await response.json();
  }

  // 触发数据同步
  async triggerSync(syncTypes?: string[]) {
    const response = await fetch(`${API_BASE_URL}/sync/trigger`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${this.token}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ sync_types: syncTypes })
    });
    return await response.json();
  }
}

// 使用示例
const api = new QMTWebAPI();

// 登录并获取数据
async function initDashboard() {
  try {
    await api.login('admin', 'admin123');
    const dashboard = await api.getDashboardSummary();
    const positions = await api.getPositions();
    
    console.log('Dashboard:', dashboard);
    console.log('Positions:', positions);
  } catch (error) {
    console.error('API Error:', error);
  }
}
```

### Python 示例

```python
import requests
import json

class QMTWebAPI:
    def __init__(self, base_url="http://localhost:8000/api"):
        self.base_url = base_url
        self.token = None
        self.session = requests.Session()
    
    def login(self, username: str, password: str):
        response = self.session.post(
            f"{self.base_url}/auth/login",
            json={"username": username, "password": password}
        )
        result = response.json()
        
        if result["success"]:
            self.token = result["data"]["access_token"]
            self.session.headers.update({
                "Authorization": f"Bearer {self.token}"
            })
        
        return result
    
    def get_dashboard_summary(self):
        response = self.session.get(f"{self.base_url}/dashboard/summary")
        return response.json()
    
    def get_positions(self, page=1, size=20):
        response = self.session.get(
            f"{self.base_url}/portfolio/positions",
            params={"page": page, "size": size}
        )
        return response.json()
    
    def get_capital_growth(self, period="1M"):
        response = self.session.get(
            f"{self.base_url}/dashboard/capital-growth",
            params={"period": period}
        )
        return response.json()
    
    def trigger_sync(self, sync_types=None):
        data = {}
        if sync_types:
            data["sync_types"] = sync_types
        
        response = self.session.post(
            f"{self.base_url}/sync/trigger",
            json=data
        )
        return response.json()

# 使用示例
if __name__ == "__main__":
    api = QMTWebAPI()
    
    # 登录
    login_result = api.login("admin", "admin123")
    if login_result["success"]:
        print("登录成功")
        
        # 获取仪表板数据
        dashboard = api.get_dashboard_summary()
        print("账户汇总:", dashboard["data"]["account_summary"])
        
        # 获取持仓信息
        positions = api.get_positions()
        print(f"持仓数量: {len(positions['data']['positions'])}")
        
        # 获取资金增长曲线
        growth = api.get_capital_growth("1M")
        print(f"增长数据点数: {len(growth['data']['growth_curve'])}")
        
        # 触发数据同步
        sync_result = api.trigger_sync(["positions", "trades"])
        print("同步任务ID:", sync_result["data"]["sync_id"])
    else:
        print("登录失败:", login_result["error"]["message"])
```

## 📝 版本更新说明

### v1.0.0 (当前版本)
- 完整的认证系统
- 仪表板数据接口
- 投资组合管理接口  
- 交易记录查询接口
- QMT数据同步接口
- 市场数据接口

### 规划中的接口
- 实时WebSocket数据推送
- 高级图表数据接口
- 策略回测接口
- 风险分析接口
- 报告导出接口

---

*此API文档详细描述了QMT-Web的所有可用接口，包括请求参数、响应格式和使用示例。建议开发者严格按照此文档进行接口调用。*

*最后更新: 2024年8月31日*