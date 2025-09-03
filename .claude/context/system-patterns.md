---
created: 2025-09-03T08:26:11Z
last_updated: 2025-09-03T08:26:11Z
version: 1.0
author: Claude Code PM System
---

# 系统架构模式

## 总体架构模式

### 分层架构 (Layered Architecture)
```
┌─────────────────────────────────────────────┐
│              前端表示层                      │  React + TypeScript
│        (BI界面、图表、仪表板)                │  Ant Design + ECharts
├─────────────────────────────────────────────┤
│             API服务层                       │  FastAPI路由
│      (数据处理、业务逻辑、认证)               │  JWT中间件
├─────────────────────────────────────────────┤
│            数据访问层                        │  跨项目数据访问
│    (读取QMT数据、文件解析、数据转换)          │  文件系统 + 数据库读取
├─────────────────────────────────────────────┤
│            外部数据源                        │  QMT项目 (D:\qmt-demo3)
│      (SQLite数据库、CSV文件、配置)           │  独立的量化交易系统
└─────────────────────────────────────────────┘
```

## 后端设计模式

### 1. 服务层模式 (Service Layer Pattern)
```python
# services/qmt_data_service.py
class QMTDataService:
    """QMT数据访问服务 - 跨项目数据读取"""
    def __init__(self):
        self.qmt_project_path = "D:/qmt-demo3"
        self.db_path = f"{self.qmt_project_path}/data/trading.db"
        
    def get_account_info(self):
        # 从QMT项目数据库读取账户信息
    
    def get_positions(self):
        # 从QMT项目文件读取持仓数据
    
    def get_trades(self):
        # 从QMT项目数据源读取交易记录

# services/snapshot_service.py  
class SnapshotService:
    """快照服务 - 数据快照和缓存管理"""
    def create_snapshot(self):
        # 创建数据快照
    
    def get_latest_snapshot(self):
        # 获取最新快照
```

**优势**:
- 业务逻辑与API层分离
- 可复用的服务组件
- 易于单元测试
- 清晰的职责分离

### 2. 依赖注入模式 (Dependency Injection)
```python
# FastAPI的依赖注入系统
from fastapi import Depends

def get_qmt_service() -> QMTDataService:
    return QMTDataService()

@app.get("/api/dashboard")
async def get_dashboard(
    qmt_service: QMTDataService = Depends(get_qmt_service)
):
    return qmt_service.get_account_info()
```

**优势**:
- 松耦合组件
- 易于测试和模拟
- 配置集中管理

### 3. 数据传输对象模式 (DTO Pattern)
```python
# 使用Pydantic模型作为DTO
class AccountInfoResponse(BaseModel):
    total_asset: float
    available_cash: float
    position_value: float
    profit_loss: float
    
class PositionInfo(BaseModel):
    symbol: str
    quantity: int
    avg_price: float
    market_value: float
```

**优势**:
- 数据结构验证
- API契约明确
- 类型安全保障

## 前端设计模式

### 1. 组件化模式 (Component Pattern)
```typescript
// 原子组件
const MetricCard: React.FC<MetricCardProps> = ({ title, value, trend }) => {
  return (
    <Card>
      <div>{title}</div>
      <div>{value}</div>
      <div>{trend}</div>
    </Card>
  );
};

// 复合组件
const Dashboard: React.FC = () => {
  const { data, loading } = useDashboardData();
  
  return (
    <div>
      <MetricCard title="总资产" value={data.totalAsset} />
      <MetricCard title="可用资金" value={data.availableCash} />
    </div>
  );
};
```

**优势**:
- 可复用UI组件
- 单一职责原则
- 易于维护和测试

### 2. 自定义Hook模式 (Custom Hooks Pattern)
```typescript
// hooks/useDashboardData.ts
export const useDashboardData = () => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  
  useEffect(() => {
    fetchDashboardData()
      .then(setData)
      .catch(setError)
      .finally(() => setLoading(false));
  }, []);
  
  return { data, loading, error };
};
```

**优势**:
- 逻辑复用
- 状态管理封装
- 关注点分离

### 3. 容器组件模式 (Container Component Pattern)
```typescript
// 容器组件 - 处理数据逻辑
const DashboardContainer: React.FC = () => {
  const { data, loading, error } = useDashboardData();
  
  if (loading) return <Spin />;
  if (error) return <Alert message={error.message} />;
  
  return <DashboardView data={data} />;
};

// 展示组件 - 纯UI展示
const DashboardView: React.FC<{data: DashboardData}> = ({ data }) => {
  return (
    <div>
      {/* 纯UI渲染 */}
    </div>
  );
};
```

**优势**:
- 数据逻辑与UI分离
- 组件职责明确
- 易于单独测试

## 数据流模式

### 1. 单向数据流 (Unidirectional Data Flow)
```
用户操作 → Action → Service → API → 数据更新 → UI重新渲染
```

### 2. 状态管理模式
```typescript
// Context + Reducer模式
const AppContext = createContext();

const appReducer = (state, action) => {
  switch (action.type) {
    case 'SET_DASHBOARD_DATA':
      return { ...state, dashboard: action.payload };
    case 'SET_LOADING':
      return { ...state, loading: action.payload };
    default:
      return state;
  }
};
```

## API设计模式

### 1. RESTful API模式
```python
# 资源为中心的API设计
GET    /api/dashboard          # 获取仪表板数据
GET    /api/positions          # 获取持仓信息
GET    /api/trades             # 获取交易记录
POST   /api/auth/login         # 用户登录
POST   /api/auth/logout        # 用户登出
```

### 2. API版本化模式
```python
# URL版本化
/api/v1/dashboard
/api/v1/positions

# 头部版本化 (推荐未来使用)
@app.get("/api/dashboard")
async def get_dashboard(version: str = Header("v1")):
    if version == "v1":
        return get_dashboard_v1()
    elif version == "v2":
        return get_dashboard_v2()
```

## 错误处理模式

### 1. 全局错误处理
```python
# 后端全局异常处理
@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    return JSONResponse(
        status_code=400,
        content={"message": str(exc), "type": "validation_error"}
    )
```

```typescript
// 前端全局错误边界
class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false };
  }
  
  static getDerivedStateFromError(error) {
    return { hasError: true };
  }
  
  render() {
    if (this.state.hasError) {
      return <ErrorPage />;
    }
    return this.props.children;
  }
}
```

## 配置管理模式

### 1. 环境驱动配置
```python
# 配置类模式
class Settings(BaseSettings):
    database_url: str = "sqlite:///./app.db"
    secret_key: str
    qmt_project_path: str
    
    class Config:
        env_file = ".env"

settings = Settings()
```

### 2. 工厂模式配置
```python
def create_app(config_name: str = "development"):
    app = FastAPI()
    
    if config_name == "development":
        app.add_middleware(CORSMiddleware, allow_origins=["*"])
    elif config_name == "production":
        app.add_middleware(CORSMiddleware, allow_origins=["https://yourdomain.com"])
    
    return app
```

## 数据访问模式

### 1. 仓储模式 (Repository Pattern)
```python
class TradingRepository:
    def __init__(self, db_session):
        self.db = db_session
    
    def get_trades_by_date(self, start_date, end_date):
        # 数据访问逻辑
        return self.db.query(Trade).filter(...)
    
    def get_positions(self):
        # QMT数据获取逻辑
        return qmt_trader.get_positions()
```

### 2. 适配器模式 (Adapter Pattern)
```python
class QMTAdapter:
    """将QMT接口适配为统一的数据接口"""
    def __init__(self, qmt_trader):
        self.trader = qmt_trader
    
    def get_account_balance(self) -> AccountBalance:
        # 将QMT返回格式转换为标准格式
        qmt_data = self.trader.balance()
        return AccountBalance(
            total=qmt_data['总资产'],
            available=qmt_data['可用资金']
        )
```

## 缓存模式

### 1. 内存缓存模式
```python
from functools import lru_cache

class DataService:
    @lru_cache(maxsize=128)
    def get_market_data(self, symbol: str):
        # 缓存市场数据，避免频繁API调用
        return self._fetch_market_data(symbol)
```

### 2. 快照模式
```python
class SnapshotService:
    def __init__(self):
        self.snapshots = {}
        self.last_update = None
    
    def get_or_create_snapshot(self, key: str):
        if self.should_refresh(key):
            self.snapshots[key] = self._create_fresh_snapshot(key)
        return self.snapshots[key]
```

## 安全模式

### 1. 认证装饰器模式
```python
def require_auth(func):
    @wraps(func)
    async def wrapper(*args, **kwargs):
        token = kwargs.get('token')
        if not validate_token(token):
            raise HTTPException(401, "Unauthorized")
        return await func(*args, **kwargs)
    return wrapper
```

### 2. 权限控制模式
```python
class PermissionChecker:
    def check_permission(self, user: User, resource: str, action: str):
        return user.has_permission(f"{resource}:{action}")

@app.get("/api/admin/users")
async def get_users(
    current_user: User = Depends(get_current_user),
    permission: PermissionChecker = Depends()
):
    permission.check_permission(current_user, "users", "read")
    return get_all_users()
```

## 监控和日志模式

### 1. 装饰器日志模式
```python
def log_execution_time(func):
    @wraps(func)
    async def wrapper(*args, **kwargs):
        start_time = time.time()
        result = await func(*args, **kwargs)
        execution_time = time.time() - start_time
        logger.info(f"{func.__name__} executed in {execution_time:.2f}s")
        return result
    return wrapper
```

### 2. 结构化日志模式
```python
import structlog

logger = structlog.get_logger()

async def process_trade_data():
    logger.info(
        "processing_trade_data",
        user_id=user.id,
        symbol=symbol,
        action="buy"
    )
```

## 测试模式

### 1. 测试依赖注入模式
```python
# 测试时替换真实依赖
def get_test_qmt_service():
    return MockQMTService()

app.dependency_overrides[get_qmt_service] = get_test_qmt_service
```

### 2. 工厂方法测试模式
```python
class TestDataFactory:
    @staticmethod
    def create_trade(symbol="AAPL", quantity=100):
        return Trade(symbol=symbol, quantity=quantity, ...)
    
    @staticmethod
    def create_user(username="testuser"):
        return User(username=username, ...)
```

## 部署模式

### 1. 简单启动模式
```bash
# 一键启动脚本
启动.bat

# 手动启动
cd backend && python main.py     # 后端服务
cd frontend && npm start         # 前端服务
```

## 性能优化模式

### 1. 懒加载模式
```typescript
// 路由级别代码分割
const Dashboard = lazy(() => import('./pages/Dashboard'));
const Trading = lazy(() => import('./pages/Trading'));

function App() {
  return (
    <Suspense fallback={<div>Loading...</div>}>
      <Routes>
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/trading" element={<Trading />} />
      </Routes>
    </Suspense>
  );
}
```

### 2. 批处理模式
```python
class BatchProcessor:
    def __init__(self, batch_size=100):
        self.batch_size = batch_size
        self.pending_items = []
    
    async def add_item(self, item):
        self.pending_items.append(item)
        if len(self.pending_items) >= self.batch_size:
            await self.process_batch()
    
    async def process_batch(self):
        # 批量处理逻辑
        await self.bulk_insert(self.pending_items)
        self.pending_items.clear()
```