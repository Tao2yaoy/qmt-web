#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
应用配置管理
使用Pydantic Settings从环境变量加载配置
"""

import os
from pathlib import Path
from typing import List
from pydantic import field_validator
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """应用配置类"""
    
    # =============================================================================
    # QMT项目集成配置
    # =============================================================================
    QMT_PROJECT_PATH: str = "D:/qmt-demo3"
    QMT_CONFIG_PATH: str = ""
    QMT_DATABASE_PATH: str = ""
    
    @field_validator('QMT_CONFIG_PATH', mode='before')
    @classmethod
    def set_qmt_config_path(cls, v, info):
        if not v:
            qmt_path = info.data.get('QMT_PROJECT_PATH', 'D:/qmt-demo3')
            return str(Path(qmt_path) / "config" / "config.json")
        return v
    
    @field_validator('QMT_DATABASE_PATH', mode='before')
    @classmethod
    def set_qmt_database_path(cls, v, info):
        if not v:
            qmt_path = info.data.get('QMT_PROJECT_PATH', 'D:/qmt-demo3')
            return str(Path(qmt_path) / "data" / "trade_data.db")
        return v
    
    # =============================================================================
    # 数据库配置
    # =============================================================================
    DATABASE_URL: str = "sqlite:///./data/qmt_web.db"
    DB_POOL_SIZE: int = 10
    DB_MAX_OVERFLOW: int = 20
    DB_POOL_TIMEOUT: int = 30
    
    # =============================================================================
    # API服务配置
    # =============================================================================
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    DEBUG: bool = True
    DOCS_URL: str = "/docs"
    REDOC_URL: str = "/redoc"
    
    # =============================================================================
    # 认证和安全配置
    # =============================================================================
    SECRET_KEY: str = "qmt-web-secret-key-change-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480  # 8小时
    SESSION_TIMEOUT_MINUTES: int = 60
    BCRYPT_ROUNDS: int = 12
    
    # =============================================================================
    # 跨域配置
    # =============================================================================
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000"
    ALLOWED_METHODS: str = "GET,POST,PUT,DELETE,OPTIONS"
    
    # =============================================================================
    # 数据同步配置
    # =============================================================================
    SYNC_INTERVAL_MINUTES: int = 5
    ENABLE_AUTO_SYNC: bool = True
    ENABLE_REAL_TIME: bool = True
    SYNC_MAX_RETRIES: int = 3
    SYNC_TIMEOUT_SECONDS: int = 30
    
    # =============================================================================
    # 日志配置
    # =============================================================================
    LOG_LEVEL: str = "INFO"
    LOG_FILE_PATH: str = "./logs/qmt_web.log"
    LOG_MAX_FILE_SIZE: int = 10  # MB
    LOG_BACKUP_COUNT: int = 5
    
    # =============================================================================
    # 前端配置
    # =============================================================================
    REACT_APP_API_URL: str = "http://localhost:8000"
    REACT_APP_TITLE: str = "QMT量化交易分析平台"
    REACT_APP_VERSION: str = "1.0.0"
    REACT_APP_WS_URL: str = "ws://localhost:8000/ws"
    
    # =============================================================================
    # 缓存配置
    # =============================================================================
    ENABLE_CACHE: bool = True
    CACHE_TYPE: str = "memory"  # memory, redis
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: str = ""
    CACHE_TTL: int = 300  # 5分钟
    
    # =============================================================================
    # 性能配置
    # =============================================================================
    RATE_LIMIT_PER_MINUTE: int = 100
    DEFAULT_PAGE_SIZE: int = 20
    MAX_PAGE_SIZE: int = 100
    MAX_FILE_SIZE: int = 10  # MB
    
    # =============================================================================
    # 监控配置
    # =============================================================================
    ENABLE_MONITORING: bool = False
    MONITORING_RETENTION_DAYS: int = 30
    HEALTH_CHECK_INTERVAL: int = 60
    
    # =============================================================================
    # 开发和调试配置
    # =============================================================================
    SHOW_ERROR_DETAILS: bool = True
    ENABLE_SQL_LOG: bool = False
    ENABLE_PROFILING: bool = False
    IS_TESTING: bool = False
    
    model_config = {
        # 环境变量文件
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        # 大小写敏感
        "case_sensitive": True,
        # 额外字段允许
        "extra": "ignore"
    }
        
    @field_validator('DEBUG', mode='before')
    @classmethod
    def parse_debug(cls, v):
        """解析布尔值"""
        if isinstance(v, str):
            return v.lower() in ('true', '1', 'yes', 'on')
        return bool(v)
    
    @field_validator('SECRET_KEY')
    @classmethod
    def validate_secret_key(cls, v):
        """验证密钥强度"""
        if len(v) < 32:
            raise ValueError('SECRET_KEY must be at least 32 characters long')
        return v
    
    @field_validator('DATABASE_URL')
    @classmethod
    def validate_database_url(cls, v):
        """验证数据库URL"""
        if v.startswith('sqlite:///'):
            # 确保SQLite数据库目录存在
            db_path = Path(v.replace('sqlite:///', ''))
            db_path.parent.mkdir(parents=True, exist_ok=True)
        return v
    
    @property
    def log_config(self) -> dict:
        """获取日志配置"""
        return {
            "version": 1,
            "disable_existing_loggers": False,
            "formatters": {
                "default": {
                    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
                },
                "detailed": {
                    "format": "%(asctime)s - %(name)s - %(levelname)s - %(pathname)s:%(lineno)d - %(message)s",
                },
            },
            "handlers": {
                "console": {
                    "class": "logging.StreamHandler",
                    "level": self.LOG_LEVEL,
                    "formatter": "default",
                    "stream": "ext://sys.stdout",
                },
                "file": {
                    "class": "logging.handlers.RotatingFileHandler",
                    "level": self.LOG_LEVEL,
                    "formatter": "detailed",
                    "filename": self.LOG_FILE_PATH,
                    "maxBytes": self.LOG_MAX_FILE_SIZE * 1024 * 1024,
                    "backupCount": self.LOG_BACKUP_COUNT,
                    "encoding": "utf8",
                },
            },
            "loggers": {
                "": {  # root logger
                    "level": self.LOG_LEVEL,
                    "handlers": ["console", "file"],
                    "propagate": False,
                },
                "uvicorn": {
                    "level": self.LOG_LEVEL,
                    "handlers": ["console"],
                    "propagate": False,
                },
            },
        }
    
    def get_qmt_config(self) -> dict:
        """获取QMT集成配置"""
        return {
            "qmt_project_path": self.QMT_PROJECT_PATH,
            "qmt_config_path": self.QMT_CONFIG_PATH,
            "qmt_database_path": self.QMT_DATABASE_PATH,
            "sync_interval_minutes": self.SYNC_INTERVAL_MINUTES,
            "enable_auto_sync": self.ENABLE_AUTO_SYNC,
            "enable_real_time": self.ENABLE_REAL_TIME,
            "sync_max_retries": self.SYNC_MAX_RETRIES,
            "sync_timeout_seconds": self.SYNC_TIMEOUT_SECONDS,
        }
    
    def get_auth_config(self) -> dict:
        """获取认证配置"""
        return {
            "secret_key": self.SECRET_KEY,
            "access_token_expire_minutes": self.ACCESS_TOKEN_EXPIRE_MINUTES,
            "session_timeout_minutes": self.SESSION_TIMEOUT_MINUTES,
            "bcrypt_rounds": self.BCRYPT_ROUNDS,
        }
    
    def get_cache_config(self) -> dict:
        """获取缓存配置"""
        return {
            "enable_cache": self.ENABLE_CACHE,
            "cache_type": self.CACHE_TYPE,
            "redis_host": self.REDIS_HOST,
            "redis_port": self.REDIS_PORT,
            "redis_db": self.REDIS_DB,
            "redis_password": self.REDIS_PASSWORD,
            "cache_ttl": self.CACHE_TTL,
        }

# 全局配置实例
_settings = None

def get_settings() -> Settings:
    """获取全局配置实例(单例模式)"""
    global _settings
    if _settings is None:
        _settings = Settings()
        # 创建必要的目录
        Path(_settings.LOG_FILE_PATH).parent.mkdir(parents=True, exist_ok=True)
        Path("data").mkdir(exist_ok=True)
    return _settings

# 配置常量
APP_NAME = "QMT-Web"
APP_VERSION = "1.0.0"
APP_DESCRIPTION = "专业的量化交易数据可视化和分析系统"

# 导出配置
__all__ = ["Settings", "get_settings", "APP_NAME", "APP_VERSION", "APP_DESCRIPTION"]