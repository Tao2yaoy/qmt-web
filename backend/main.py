#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
QMT-Web 后端服务主入口
基于FastAPI构建的量化交易数据展示平台
"""

import os
import sys
import logging
from pathlib import Path
from contextlib import asynccontextmanager

# 添加应用根目录到Python路径
app_root = Path(__file__).parent
sys.path.insert(0, str(app_root))

import uvicorn
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.openapi.utils import get_openapi
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse, FileResponse, HTMLResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

# 导入配置和环境变量
from dotenv import load_dotenv
load_dotenv()

# 导入配置（安全导入）
try:
    from app.core.config import get_settings
    settings = get_settings()
except Exception as e:
    print(f"配置加载失败: {e}")
    print("使用默认配置启动...")
    settings = None

# 导入其他模块（可选）
try:
    from app.core.database import init_database, create_default_user
    database_available = True
except Exception:
    database_available = False

# API路由
try:
    from app.api.auth import auth_router
    auth_available = True
except Exception as e:
    print(f"Authentication module not available: {e}")
    auth_available = False

try:
    from app.api.dashboard import dashboard_router
    dashboard_available = True
except Exception as e:
    print(f"Dashboard module not available: {e}")
    dashboard_available = False

try:
    from app.api.trading import trading_router
    trading_available = True
except Exception as e:
    print(f"Trading module not available: {e}")
    trading_available = False

try:
    from app.api.users import users_router
    users_available = True
except Exception as e:
    print(f"Users module not available: {e}")
    users_available = False

# 其他路由（暂时注释，避免导入错误）
# from app.api.portfolio import portfolio_router
# from app.api.sync import sync_router

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('logs/qmt_web.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)

# settings已在上面定义，移除重复定义

@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时初始化
    print("QMT-Web application starting...")
    
    try:
        # 确保日志目录存在
        Path("logs").mkdir(exist_ok=True)
        Path("data").mkdir(exist_ok=True)
        
        # 初始化数据库（如果可用）
        if database_available:
            print("Initializing database...")
            try:
                await init_database()
                await create_default_user()
                print("Database initialization completed")
            except Exception as e:
                print(f"Database initialization failed: {e}")
        else:
            print("Database module not available, skipping initialization")
        
        print("QMT-Web application startup completed")
        
    except Exception as e:
        print(f"Application startup failed: {e}")
        # 不抛出异常，允许应用以基本模式启动
    
    yield
    
    # 关闭时清理
    print("QMT-Web application is shutting down...")

# 创建FastAPI应用
app = FastAPI(
    title="QMT量化交易分析平台",
    description="专业的量化交易数据可视化和分析系统",
    version="1.0.0",
    docs_url="/docs" if not settings or settings.DEBUG else None,
    redoc_url="/redoc" if not settings or settings.DEBUG else None,
    lifespan=lifespan
)

# 配置CORS中间件
allowed_origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:3001",
    "http://127.0.0.1:3001",
]

if settings and hasattr(settings, 'ALLOWED_ORIGINS'):
    origins_str = getattr(settings, 'ALLOWED_ORIGINS', '')
    if origins_str:
        allowed_origins.extend([origin.strip() for origin in origins_str.split(',')])

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# 基础路由
@app.get("/", tags=["基础"])
async def root():
    """根路径健康检查"""
    return {
        "success": True,
        "data": {
            "service": "QMT-Web API",
            "version": "1.0.0",
            "status": "healthy",
            "message": "QMT量化交易分析平台API服务正在运行"
        }
    }

@app.get("/api/health", tags=["系统"])
async def health_check():
    """系统健康检查"""
    health_status = {
        "status": "healthy",
        "timestamp": "2024-08-31T10:30:00Z",
        "checks": {
            "service": "healthy",
            "config": "loaded" if settings else "default",
            "database": "not_checked",
            "qmt_connection": "not_checked"
        }
    }
    
    # 检查QMT项目路径
    if settings and hasattr(settings, 'QMT_PROJECT_PATH'):
        qmt_path = Path(settings.QMT_PROJECT_PATH)
        if qmt_path.exists():
            health_status["checks"]["qmt_path"] = "found"
        else:
            health_status["checks"]["qmt_path"] = "not_found"
            health_status["status"] = "degraded"
    
    return {
        "success": True,
        "data": health_status
    }

@app.get("/api/info", tags=["系统"])
async def system_info():
    """系统信息"""
    return {
        "success": True,
        "data": {
            "name": "QMT-Web",
            "version": "1.0.0",
            "description": "专业的量化交易数据可视化和分析系统",
            "python_version": f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
            "fastapi_version": "0.104.1",
            "debug_mode": settings.DEBUG if settings else True,
            "config_loaded": settings is not None
        }
    }

# 注册API路由
if auth_available:
    app.include_router(auth_router, prefix="/auth", tags=["认证"])

if dashboard_available:
    app.include_router(dashboard_router, prefix="/api/dashboard", tags=["仪表板"])

if trading_available:
    app.include_router(trading_router, prefix="/api/trading", tags=["交易数据"])

if users_available:
    app.include_router(users_router, prefix="/api/users", tags=["用户管理"])

# 其他路由（暂时注释，避免导入错误）
# app.include_router(portfolio_router, prefix="/api/portfolio", tags=["持仓分析"])
# app.include_router(sync_router, prefix="/api/sync", tags=["数据同步"])

# 全局异常处理
@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """HTTP异常处理"""
    logger.warning(f"HTTP异常: {exc.status_code} - {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": True,
            "message": exc.detail,
            "status_code": exc.status_code
        }
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """请求验证异常处理"""
    logger.warning(f"请求验证失败: {exc.errors()}")
    return JSONResponse(
        status_code=422,
        content={
            "error": True,
            "message": "请求参数验证失败",
            "details": exc.errors()
        }
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """全局异常处理"""
    logger.error(f"未处理的异常: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": True,
            "message": "服务器内部错误，请稍后重试"
        }
    )

# 根路径处理 - 服务前端应用
@app.get("/", response_class=HTMLResponse)
async def serve_frontend():
    """服务前端应用"""
    frontend_build_path = Path("../frontend/build")
    frontend_index = frontend_build_path / "index.html"
    
    if frontend_index.exists():
        return FileResponse(frontend_index)
    else:
        # 如果前端未构建，显示API信息页面
        return HTMLResponse(content=f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>QMT量化交易分析平台</title>
            <meta charset="utf-8">
            <style>
                body {{ 
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif;
                    background: linear-gradient(135deg, #0f172a, #1e293b);
                    color: white; 
                    margin: 0;
                    min-height: 100vh;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                }}
                .container {{ 
                    text-align: center; 
                    max-width: 600px;
                    padding: 40px 20px;
                }}
                .logo {{ font-size: 4rem; margin-bottom: 20px; }}
                .title {{ font-size: 2.5rem; margin-bottom: 10px; font-weight: 600; }}
                .subtitle {{ font-size: 1.2rem; color: #64748b; margin-bottom: 40px; }}
                .links {{ display: flex; justify-content: center; gap: 20px; flex-wrap: wrap; }}
                .link {{ 
                    display: inline-block;
                    padding: 12px 24px;
                    background: rgba(99, 102, 241, 0.1);
                    border: 1px solid #6366f1;
                    border-radius: 8px;
                    color: #6366f1;
                    text-decoration: none;
                    transition: all 0.3s ease;
                }}
                .link:hover {{
                    background: rgba(99, 102, 241, 0.2);
                    transform: translateY(-2px);
                }}
                .status {{
                    margin-top: 30px;
                    padding: 20px;
                    background: rgba(16, 185, 129, 0.1);
                    border: 1px solid #10b981;
                    border-radius: 8px;
                    font-size: 0.9rem;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="logo">📊</div>
                <div class="title">QMT量化交易分析平台</div>
                <div class="subtitle">专业的量化交易数据可视化和分析系统</div>
                
                <div class="links">
                    <a href="/docs" class="link">📚 API文档</a>
                    <a href="/redoc" class="link">📖 API参考</a>
                    <a href="/api/health" class="link">🔍 健康检查</a>
                </div>
                
                <div class="status">
                    <strong>🚀 后端服务运行中</strong><br>
                    版本: {app.version}<br>
                    前端应用构建后将自动服务
                </div>
            </div>
        </body>
        </html>
        """)


# API信息端点
@app.get("/api/info")
async def api_info():
    """API基本信息"""
    return {
        "name": app.title,
        "version": app.version,
        "description": app.description,
        "docs_url": app.docs_url,
        "redoc_url": app.redoc_url,
        "endpoints": {
            "auth": "/api/auth",
            "dashboard": "/api/dashboard", 
            "portfolio": "/api/portfolio",
            "trading": "/api/trading",
            "sync": "/api/sync"
        }
    }


if __name__ == "__main__":
    # 开发环境直接运行
    print("Starting QMT-Web development server...")
    
    # 配置日志
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    
    # 获取运行配置
    host = settings.API_HOST if settings else "0.0.0.0"
    port = settings.API_PORT if settings else 8000
    debug = settings.DEBUG if settings else True
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=debug,
        log_level="info" if debug else "warning",
        access_log=debug
    )