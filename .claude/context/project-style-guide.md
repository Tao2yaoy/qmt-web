---
created: 2025-09-03T08:26:11Z
last_updated: 2025-09-03T08:26:11Z
version: 1.0
author: Claude Code PM System
---

# 项目编码规范

## 代码风格总则

### 核心原则
- **一致性优先**: 遵循既定模式，保持代码风格统一
- **可读性第一**: 代码应当自解释，优先选择清晰的命名和结构
- **简洁实用**: 避免过度工程化，选择最简洁的解决方案
- **安全优先**: 所有代码都应考虑安全性，避免常见安全漏洞

## Python后端编码规范

### 文件和模块命名
```python
# 文件命名：使用snake_case
qmt_data_service.py
user_auth_service.py
trading_api_handler.py

# 模块导入顺序
# 1. 标准库
import os
import sys
from datetime import datetime

# 2. 第三方库
import pandas as pd
from fastapi import FastAPI, Depends
from pydantic import BaseModel

# 3. 本地模块
from app.core.config import settings
from app.services.qmt_service import QMTDataService
```

### 类命名和结构
```python
# 类名：使用PascalCase
class QMTDataService:
    """QMT数据服务类
    
    负责与QMT系统的数据交互，提供统一的数据访问接口。
    
    Attributes:
        trader: QMT交易接口实例
        config: 服务配置信息
    """
    
    def __init__(self, config: dict):
        self.trader = self._init_trader(config)
        self.config = config
        self._logger = self._init_logger()
    
    def get_account_balance(self) -> AccountBalance:
        """获取账户资金信息
        
        Returns:
            AccountBalance: 账户资金信息对象
            
        Raises:
            QMTConnectionError: QMT连接失败时抛出
        """
        try:
            raw_data = self.trader.balance()
            return self._parse_balance_data(raw_data)
        except Exception as e:
            self._logger.error(f"获取账户资金失败: {str(e)}")
            raise QMTConnectionError(f"QMT连接异常: {str(e)}")
```

### 函数命名和参数
```python
# 函数名：使用snake_case，动词开头
def get_position_data(symbol: str = None, start_date: str = None) -> List[Position]:
    """获取持仓数据
    
    Args:
        symbol: 股票代码，为None时返回所有持仓
        start_date: 开始日期，格式为'YYYY-MM-DD'
        
    Returns:
        List[Position]: 持仓信息列表
    """
    pass

def calculate_portfolio_risk(positions: List[Position], 
                           confidence_level: float = 0.95) -> RiskMetrics:
    """计算投资组合风险指标"""
    pass

def validate_trading_data(data: dict) -> bool:
    """验证交易数据格式和内容"""
    pass
```

### 常量和配置
```python
# 常量命名：使用UPPER_CASE
API_VERSION = "v1"
MAX_RETRY_ATTEMPTS = 3
DEFAULT_TIMEOUT_SECONDS = 30
QMT_DATA_REFRESH_INTERVAL = 5

# 枚举类
class TradeSide(str, Enum):
    BUY = "buy"
    SELL = "sell"

class OrderStatus(str, Enum):
    PENDING = "pending"
    FILLED = "filled"
    CANCELLED = "cancelled"
    REJECTED = "rejected"
```

### API路由规范
```python
# API路由：RESTful风格，使用复数名词
from fastapi import APIRouter, HTTPException, Depends

router = APIRouter(prefix="/api/v1", tags=["trading"])

@router.get("/positions", response_model=List[PositionResponse])
async def get_positions(
    symbol: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    qmt_service: QMTDataService = Depends(get_qmt_service)
) -> List[PositionResponse]:
    """获取持仓信息"""
    try:
        positions = await qmt_service.get_positions(symbol)
        return [PositionResponse.from_orm(pos) for pos in positions]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/orders", response_model=OrderResponse)
async def create_order(
    order_request: OrderRequest,
    current_user: User = Depends(get_current_user)
) -> OrderResponse:
    """创建订单"""
    pass
```

### 数据模型规范
```python
from pydantic import BaseModel, validator
from datetime import datetime
from typing import Optional

class BaseResponseModel(BaseModel):
    """响应模型基类"""
    success: bool = True
    message: str = "操作成功"
    timestamp: datetime = datetime.utcnow()

class PositionResponse(BaseResponseModel):
    """持仓信息响应模型"""
    symbol: str
    name: str
    quantity: int
    avg_price: float
    current_price: float
    market_value: float
    profit_loss: float
    profit_loss_rate: float
    
    @validator('quantity')
    def quantity_must_be_positive(cls, v):
        if v < 0:
            raise ValueError('持仓数量不能为负数')
        return v
    
    @validator('avg_price', 'current_price')
    def price_must_be_positive(cls, v):
        if v <= 0:
            raise ValueError('价格必须大于0')
        return v

class PaginatedResponse(BaseModel):
    """分页响应模型"""
    items: List[BaseModel]
    total: int
    page: int
    size: int
    pages: int
```

### 错误处理规范
```python
# 自定义异常类
class QMTWebException(Exception):
    """QMT-Web基础异常类"""
    def __init__(self, message: str, error_code: str = None):
        self.message = message
        self.error_code = error_code
        super().__init__(self.message)

class QMTConnectionError(QMTWebException):
    """QMT连接异常"""
    pass

class DataValidationError(QMTWebException):
    """数据验证异常"""
    pass

# 全局异常处理器
@app.exception_handler(QMTWebException)
async def qmt_web_exception_handler(request: Request, exc: QMTWebException):
    return JSONResponse(
        status_code=400,
        content={
            "success": False,
            "message": exc.message,
            "error_code": exc.error_code,
            "timestamp": datetime.utcnow().isoformat()
        }
    )
```

## TypeScript前端编码规范

### 文件和组件命名
```typescript
// 文件命名规范
Dashboard.tsx              // 页面组件：PascalCase
MetricCard.tsx             // UI组件：PascalCase
useDashboardData.ts        // Hooks：camelCase + use前缀
api.service.ts             // 服务类：camelCase + 功能描述
types.ts                   // 类型定义：camelCase
constants.ts               // 常量文件：camelCase

// 目录结构
src/
├── components/            # 通用组件
│   ├── UI/               # 基础UI组件
│   │   ├── Button/       # 组件目录
│   │   │   ├── Button.tsx
│   │   │   ├── Button.styles.ts
│   │   │   ├── Button.test.tsx
│   │   │   └── index.ts  # 导出文件
├── pages/                # 页面组件
├── hooks/                # 自定义Hooks
├── services/             # API服务
├── types/                # 类型定义
├── utils/                # 工具函数
└── constants/            # 常量定义
```

### 组件开发规范
```typescript
// 组件Props类型定义
interface MetricCardProps {
  title: string;
  value: number | string;
  trend?: 'up' | 'down' | 'neutral';
  loading?: boolean;
  precision?: number;
  onClick?: () => void;
}

// 函数组件规范
const MetricCard: React.FC<MetricCardProps> = ({
  title,
  value,
  trend = 'neutral',
  loading = false,
  precision = 2,
  onClick
}) => {
  // Hooks声明
  const [isHovered, setIsHovered] = useState<boolean>(false);
  const { formatCurrency } = useFormatter();
  
  // 计算属性
  const displayValue = useMemo(() => {
    if (typeof value === 'number') {
      return precision > 0 ? value.toFixed(precision) : value.toString();
    }
    return value;
  }, [value, precision]);
  
  // 事件处理函数
  const handleClick = useCallback(() => {
    onClick?.();
  }, [onClick]);
  
  const handleMouseEnter = useCallback(() => {
    setIsHovered(true);
  }, []);
  
  const handleMouseLeave = useCallback(() => {
    setIsHovered(false);
  }, []);
  
  // 渲染逻辑
  if (loading) {
    return <Skeleton />;
  }
  
  return (
    <Card
      className={`metric-card ${trend} ${isHovered ? 'hovered' : ''}`}
      onClick={handleClick}
      onMouseEnter={handleMouseEnter}
      onMouseLeave={handleMouseLeave}
    >
      <div className="metric-card__title">{title}</div>
      <div className="metric-card__value">{displayValue}</div>
      {trend !== 'neutral' && (
        <div className={`metric-card__trend metric-card__trend--${trend}`}>
          <TrendIcon type={trend} />
        </div>
      )}
    </Card>
  );
};

export default MetricCard;
```

### Hooks开发规范
```typescript
// 自定义Hook类型定义
interface UseDashboardDataReturn {
  data: DashboardData | null;
  loading: boolean;
  error: Error | null;
  refetch: () => Promise<void>;
}

interface UseDashboardDataOptions {
  autoRefresh?: boolean;
  refreshInterval?: number;
}

// 自定义Hook实现
export const useDashboardData = (
  options: UseDashboardDataOptions = {}
): UseDashboardDataReturn => {
  const { autoRefresh = true, refreshInterval = 5000 } = options;
  
  // 状态管理
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<Error | null>(null);
  
  // API服务
  const dashboardApi = useMemo(() => new DashboardApiService(), []);
  
  // 数据获取函数
  const fetchData = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const response = await dashboardApi.getDashboardData();
      setData(response.data);
    } catch (err) {
      setError(err instanceof Error ? err : new Error('Unknown error'));
    } finally {
      setLoading(false);
    }
  }, [dashboardApi]);
  
  // 自动刷新逻辑
  useEffect(() => {
    if (!autoRefresh) return;
    
    const interval = setInterval(fetchData, refreshInterval);
    return () => clearInterval(interval);
  }, [autoRefresh, refreshInterval, fetchData]);
  
  // 初始化数据加载
  useEffect(() => {
    fetchData();
  }, [fetchData]);
  
  return {
    data,
    loading,
    error,
    refetch: fetchData
  };
};
```

### API服务规范
```typescript
// API响应类型定义
interface ApiResponse<T> {
  success: boolean;
  message: string;
  data: T;
  timestamp: string;
}

interface PaginatedApiResponse<T> extends ApiResponse<T[]> {
  pagination: {
    total: number;
    page: number;
    size: number;
    pages: number;
  };
}

// API服务类
export class DashboardApiService {
  private readonly baseURL: string;
  private readonly httpClient: AxiosInstance;
  
  constructor() {
    this.baseURL = process.env.REACT_APP_API_URL || 'http://localhost:8000';
    this.httpClient = axios.create({
      baseURL: this.baseURL,
      timeout: 10000,
      headers: {
        'Content-Type': 'application/json',
      },
    });
    
    this.setupInterceptors();
  }
  
  private setupInterceptors(): void {
    // 请求拦截器
    this.httpClient.interceptors.request.use(
      (config) => {
        const token = localStorage.getItem('access_token');
        if (token) {
          config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
      },
      (error) => Promise.reject(error)
    );
    
    // 响应拦截器
    this.httpClient.interceptors.response.use(
      (response) => response,
      (error) => {
        if (error.response?.status === 401) {
          // 处理认证失效
          localStorage.removeItem('access_token');
          window.location.href = '/login';
        }
        return Promise.reject(error);
      }
    );
  }
  
  async getDashboardData(): Promise<ApiResponse<DashboardData>> {
    const response = await this.httpClient.get<ApiResponse<DashboardData>>('/api/v1/dashboard');
    return response.data;
  }
  
  async getPositions(params?: PositionQueryParams): Promise<ApiResponse<Position[]>> {
    const response = await this.httpClient.get<ApiResponse<Position[]>>('/api/v1/positions', {
      params,
    });
    return response.data;
  }
}
```

### 类型定义规范
```typescript
// 基础数据类型
export interface BaseEntity {
  id: string;
  created_at: string;
  updated_at: string;
}

// 业务数据类型
export interface User extends BaseEntity {
  username: string;
  email: string;
  is_active: boolean;
  roles: string[];
}

export interface Position {
  symbol: string;
  name: string;
  quantity: number;
  avg_price: number;
  current_price: number;
  market_value: number;
  profit_loss: number;
  profit_loss_rate: number;
}

export interface DashboardData {
  account_info: AccountInfo;
  positions: Position[];
  recent_trades: Trade[];
  risk_metrics: RiskMetrics;
}

// 枚举类型
export enum TradeSide {
  BUY = 'buy',
  SELL = 'sell'
}

export enum OrderStatus {
  PENDING = 'pending',
  FILLED = 'filled',
  CANCELLED = 'cancelled',
  REJECTED = 'rejected'
}

// 联合类型
export type Theme = 'light' | 'dark';
export type TrendDirection = 'up' | 'down' | 'neutral';
export type ChartType = 'line' | 'bar' | 'pie' | 'heatmap';

// 泛型工具类型
export type Optional<T, K extends keyof T> = Omit<T, K> & Partial<Pick<T, K>>;
export type RequiredProps<T, K extends keyof T> = T & Required<Pick<T, K>>;
```

## 样式和UI规范

### CSS/SCSS规范
```scss
// 变量命名：kebab-case with prefix
$primary-color: #1890ff;
$success-color: #52c41a;
$error-color: #ff4d4f;
$warning-color: #faad14;

$font-size-base: 14px;
$font-size-large: 16px;
$font-size-small: 12px;

$spacing-xs: 4px;
$spacing-sm: 8px;
$spacing-md: 16px;
$spacing-lg: 24px;
$spacing-xl: 32px;

// 类名命名：BEM方法论
.metric-card {
  padding: $spacing-md;
  border-radius: 8px;
  background: #ffffff;
  border: 1px solid #f0f0f0;
  transition: all 0.3s ease;
  
  &__title {
    font-size: $font-size-small;
    color: #8c8c8c;
    margin-bottom: $spacing-xs;
  }
  
  &__value {
    font-size: $font-size-large;
    font-weight: 600;
    color: #262626;
  }
  
  &__trend {
    margin-top: $spacing-xs;
    display: flex;
    align-items: center;
    
    &--up {
      color: $success-color;
    }
    
    &--down {
      color: $error-color;
    }
  }
  
  &:hover {
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  }
  
  &--loading {
    opacity: 0.6;
    pointer-events: none;
  }
}

// 响应式设计
@media (max-width: 768px) {
  .metric-card {
    padding: $spacing-sm;
    
    &__title {
      font-size: 11px;
    }
    
    &__value {
      font-size: $font-size-base;
    }
  }
}
```

### 主题和设计令牌
```typescript
// 设计令牌定义
export const theme = {
  colors: {
    primary: '#1890ff',
    success: '#52c41a',
    warning: '#faad14',
    error: '#ff4d4f',
    neutral: {
      50: '#fafafa',
      100: '#f5f5f5',
      200: '#f0f0f0',
      300: '#d9d9d9',
      400: '#bfbfbf',
      500: '#8c8c8c',
      600: '#595959',
      700: '#434343',
      800: '#262626',
      900: '#1f1f1f',
    },
  },
  
  typography: {
    fontFamily: 'system-ui, -apple-system, sans-serif',
    fontSize: {
      xs: '12px',
      sm: '14px',
      base: '16px',
      lg: '18px',
      xl: '20px',
      '2xl': '24px',
    },
    fontWeight: {
      normal: 400,
      medium: 500,
      semibold: 600,
      bold: 700,
    },
  },
  
  spacing: {
    xs: '4px',
    sm: '8px',
    md: '16px',
    lg: '24px',
    xl: '32px',
    '2xl': '48px',
  },
  
  borderRadius: {
    sm: '4px',
    base: '8px',
    lg: '12px',
    full: '9999px',
  },
  
  shadows: {
    sm: '0 1px 2px rgba(0, 0, 0, 0.05)',
    base: '0 1px 3px rgba(0, 0, 0, 0.1)',
    lg: '0 4px 6px rgba(0, 0, 0, 0.1)',
    xl: '0 10px 15px rgba(0, 0, 0, 0.1)',
  },
};
```

## 测试规范

### 单元测试规范
```typescript
// 测试文件命名：*.test.tsx / *.test.ts
// MetricCard.test.tsx

import { render, screen, fireEvent } from '@testing-library/react';
import '@testing-library/jest-dom';
import MetricCard from './MetricCard';

describe('MetricCard', () => {
  const defaultProps = {
    title: '总资产',
    value: 100000,
  };
  
  it('应该正确渲染标题和数值', () => {
    render(<MetricCard {...defaultProps} />);
    
    expect(screen.getByText('总资产')).toBeInTheDocument();
    expect(screen.getByText('100000.00')).toBeInTheDocument();
  });
  
  it('应该根据trend属性显示正确的样式', () => {
    const { rerender } = render(
      <MetricCard {...defaultProps} trend="up" />
    );
    
    const card = screen.getByRole('button');
    expect(card).toHaveClass('metric-card up');
    
    rerender(<MetricCard {...defaultProps} trend="down" />);
    expect(card).toHaveClass('metric-card down');
  });
  
  it('点击时应该调用onClick回调', () => {
    const handleClick = jest.fn();
    render(<MetricCard {...defaultProps} onClick={handleClick} />);
    
    fireEvent.click(screen.getByRole('button'));
    expect(handleClick).toHaveBeenCalledTimes(1);
  });
  
  it('loading状态应该显示骨架屏', () => {
    render(<MetricCard {...defaultProps} loading />);
    
    expect(screen.getByTestId('skeleton')).toBeInTheDocument();
    expect(screen.queryByText('总资产')).not.toBeInTheDocument();
  });
});
```

### API测试规范
```python
# test_dashboard_api.py

import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch

from main import app
from app.services.qmt_service import QMTDataService

client = TestClient(app)

class TestDashboardAPI:
    """仪表板API测试"""
    
    @pytest.fixture
    def mock_qmt_service(self):
        with patch('app.dependencies.get_qmt_service') as mock:
            service = Mock(spec=QMTDataService)
            mock.return_value = service
            yield service
    
    @pytest.fixture
    def auth_headers(self):
        # 创建测试用户和token
        response = client.post("/api/v1/auth/login", json={
            "username": "testuser",
            "password": "testpass"
        })
        token = response.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}
    
    def test_get_dashboard_success(self, mock_qmt_service, auth_headers):
        """测试成功获取仪表板数据"""
        # 设置mock数据
        mock_qmt_service.get_account_info.return_value = {
            "total_asset": 100000.0,
            "available_cash": 20000.0,
            "position_value": 80000.0,
            "profit_loss": 5000.0
        }
        
        # 执行请求
        response = client.get("/api/v1/dashboard", headers=auth_headers)
        
        # 验证响应
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "account_info" in data["data"]
        assert data["data"]["account_info"]["total_asset"] == 100000.0
    
    def test_get_dashboard_unauthorized(self):
        """测试未授权访问"""
        response = client.get("/api/v1/dashboard")
        
        assert response.status_code == 401
        assert "Unauthorized" in response.json()["detail"]
    
    def test_get_dashboard_qmt_error(self, mock_qmt_service, auth_headers):
        """测试QMT连接错误"""
        mock_qmt_service.get_account_info.side_effect = Exception("QMT连接失败")
        
        response = client.get("/api/v1/dashboard", headers=auth_headers)
        
        assert response.status_code == 500
        data = response.json()
        assert data["success"] is False
        assert "QMT连接失败" in data["message"]
```

## 文档规范

### 代码注释规范
```python
def calculate_sharpe_ratio(returns: List[float], 
                          risk_free_rate: float = 0.03) -> float:
    """计算夏普比率
    
    夏普比率是衡量投资组合收益率相对于无风险收益率的超额收益
    与其波动率之比的指标，用于评估风险调整后的投资表现。
    
    Args:
        returns: 收益率序列，日收益率列表
        risk_free_rate: 无风险收益率，默认3%年化收益率
        
    Returns:
        float: 夏普比率值，值越高表示风险调整后收益越好
        
    Raises:
        ValueError: 当收益率序列为空或长度不足时抛出
        
    Example:
        >>> returns = [0.01, -0.02, 0.03, 0.005, -0.01]
        >>> sharpe = calculate_sharpe_ratio(returns, 0.02)
        >>> print(f"夏普比率: {sharpe:.4f}")
    """
    if not returns or len(returns) < 2:
        raise ValueError("收益率序列长度必须大于等于2")
    
    # 将年化无风险利率转换为日收益率
    daily_risk_free = risk_free_rate / 252
    
    # 计算超额收益
    excess_returns = [r - daily_risk_free for r in returns]
    
    # 计算超额收益的均值和标准差
    mean_excess = sum(excess_returns) / len(excess_returns)
    std_excess = calculate_std_deviation(excess_returns)
    
    # 避免除零错误
    if std_excess == 0:
        return 0.0
    
    # 年化夏普比率
    return (mean_excess / std_excess) * (252 ** 0.5)
```

### API文档规范
```python
from fastapi import APIRouter
from pydantic import BaseModel, Field

class PositionQueryParams(BaseModel):
    """持仓查询参数"""
    symbol: Optional[str] = Field(None, description="股票代码，为空时返回所有持仓")
    start_date: Optional[str] = Field(None, description="开始日期，格式：YYYY-MM-DD")
    end_date: Optional[str] = Field(None, description="结束日期，格式：YYYY-MM-DD")

@router.get("/positions", 
           summary="获取持仓信息",
           description="获取用户当前持仓信息，支持按股票代码和日期范围筛选",
           response_description="返回持仓信息列表")
async def get_positions(
    params: PositionQueryParams = Depends(),
    current_user: User = Depends(get_current_user)
) -> List[PositionResponse]:
    """
    获取用户持仓信息
    
    - **symbol**: 可选，指定股票代码获取单只股票持仓
    - **start_date**: 可选，持仓开始日期筛选
    - **end_date**: 可选，持仓结束日期筛选
    
    返回包含以下信息的持仓列表：
    - 股票代码和名称
    - 持仓数量和均价
    - 当前市价和市值
    - 盈亏金额和比例
    """
    pass
```

## 安全规范

### 数据安全
```python
# 敏感信息处理
import hashlib
import secrets
from cryptography.fernet import Fernet

class SecurityManager:
    """安全管理器"""
    
    @staticmethod
    def hash_password(password: str) -> str:
        """密码哈希"""
        salt = secrets.token_hex(32)
        hashed = hashlib.pbkdf2_hmac('sha256', 
                                    password.encode('utf-8'), 
                                    salt.encode('utf-8'), 
                                    100000)
        return f"{salt}:{hashed.hex()}"
    
    @staticmethod
    def encrypt_sensitive_data(data: str, key: bytes) -> str:
        """敏感数据加密"""
        f = Fernet(key)
        encrypted_data = f.encrypt(data.encode())
        return encrypted_data.decode()
    
    @staticmethod
    def sanitize_input(input_str: str) -> str:
        """输入数据清理"""
        # 移除潜在的SQL注入字符
        dangerous_chars = ["'", '"', ';', '--', '/*', '*/', 'xp_', 'sp_']
        sanitized = input_str
        for char in dangerous_chars:
            sanitized = sanitized.replace(char, '')
        return sanitized.strip()
```

### 输入验证
```typescript
// 前端输入验证
export const validators = {
  // 股票代码验证
  stockSymbol: (symbol: string): boolean => {
    const pattern = /^[0-9]{6}$/;
    return pattern.test(symbol);
  },
  
  // 金额验证
  amount: (amount: number): boolean => {
    return amount > 0 && amount <= 999999999.99;
  },
  
  // 日期格式验证
  dateFormat: (date: string): boolean => {
    const pattern = /^\d{4}-\d{2}-\d{2}$/;
    return pattern.test(date) && !isNaN(Date.parse(date));
  },
  
  // 用户名验证
  username: (username: string): boolean => {
    const pattern = /^[a-zA-Z0-9_]{3,20}$/;
    return pattern.test(username);
  }
};

// 使用示例
const handleSymbolChange = (value: string) => {
  if (!validators.stockSymbol(value)) {
    setError('股票代码格式不正确，应为6位数字');
    return;
  }
  setSymbol(value);
};
```

## 性能规范

### 代码性能优化
```typescript
// React性能优化
import React, { memo, useMemo, useCallback } from 'react';

// 组件记忆化
const ExpensiveComponent = memo<ExpensiveComponentProps>(({ data, onUpdate }) => {
  // 计算属性缓存
  const processedData = useMemo(() => {
    return data.map(item => ({
      ...item,
      processedValue: expensiveCalculation(item.value)
    }));
  }, [data]);
  
  // 事件处理函数缓存
  const handleUpdate = useCallback((id: string, newValue: any) => {
    onUpdate(id, newValue);
  }, [onUpdate]);
  
  return (
    <div>
      {processedData.map(item => (
        <ItemComponent 
          key={item.id} 
          item={item} 
          onUpdate={handleUpdate} 
        />
      ))}
    </div>
  );
});

// 虚拟滚动实现
const VirtualizedTable: React.FC<{items: any[]}> = ({ items }) => {
  const [startIndex, setStartIndex] = useState(0);
  const [endIndex, setEndIndex] = useState(20);
  
  const visibleItems = useMemo(() => {
    return items.slice(startIndex, endIndex);
  }, [items, startIndex, endIndex]);
  
  return (
    <div className="virtualized-table">
      {visibleItems.map(item => (
        <TableRow key={item.id} item={item} />
      ))}
    </div>
  );
};
```

这套编码规范确保了QMT-Web项目的代码质量、可维护性和团队协作效率。所有开发者都应严格遵循这些规范，并在代码审查中重点检查规范遵循情况。