from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Dict, Any, Optional
from app.services.snapshot_service import snapshot_service
from app.api.auth import get_current_user
import logging

logger = logging.getLogger(__name__)
trading_router = APIRouter()

@trading_router.get("/dashboard")
async def get_dashboard_data(current_user = Depends(get_current_user)):
    """获取仪表板数据 - 从快照数据库获取"""
    try:
        data = snapshot_service.get_dashboard_data()
        return {
            "success": True,
            "data": data
        }
    except Exception as e:
        logger.error(f"获取仪表板数据失败: {e}")
        raise HTTPException(status_code=500, detail="获取仪表板数据失败")

@trading_router.get("/positions")
async def get_positions(current_user = Depends(get_current_user)):
    """获取持仓数据 - 从快照数据库获取"""
    try:
        positions = snapshot_service.get_positions()
        return {
            "success": True,
            "data": positions
        }
    except Exception as e:
        logger.error(f"获取持仓数据失败: {e}")
        raise HTTPException(status_code=500, detail="获取持仓数据失败")

@trading_router.get("/trades")
async def get_trades(
    stock_code: Optional[str] = Query(None, description="股票代码"),
    days: int = Query(30, description="查询天数"),
    current_user = Depends(get_current_user)
):
    """获取交易记录 - 从交易数据库获取"""
    try:
        # 暂时返回当日交易数据
        trades = snapshot_service.get_today_trades()
        return {
            "success": True,
            "data": trades
        }
    except Exception as e:
        logger.error(f"获取交易记录失败: {e}")
        raise HTTPException(status_code=500, detail="获取交易记录失败")

@trading_router.get("/status")
async def get_connection_status(current_user = Depends(get_current_user)):
    """获取连接状态"""
    try:
        status = {
            'qmt_connected': True,  # 使用快照数据，视为连接成功
            'database_available': True,
            'data_source': 'snapshot_db',
            'last_update': None
        }
        return {
            "success": True,
            "data": status
        }
    except Exception as e:
        logger.error(f"获取连接状态失败: {e}")
        raise HTTPException(status_code=500, detail="获取连接状态失败")

@trading_router.get("/asset-history")
async def get_asset_history(days: int = 30, current_user=Depends(get_current_user)):
    """获取历史资产数据用于净值曲线"""
    try:
        logger.info(f"获取历史资产数据，天数: {days}")
        
        history = snapshot_service.get_asset_history(days=days)
        
        return {
            "success": True,
            "data": history
        }
    except Exception as e:
        logger.error(f"获取历史资产数据失败: {e}")
        raise HTTPException(status_code=500, detail="获取历史资产数据失败")

@trading_router.get("/daily-pnl")
async def get_daily_profit_loss(days: int = 90, current_user=Depends(get_current_user)):
    """获取每日盈亏数据用于热力图"""
    try:
        logger.info(f"获取每日盈亏数据，天数: {days}")
        
        daily_pnl = snapshot_service.get_daily_profit_loss(days=days)
        
        return {
            "success": True,
            "data": daily_pnl
        }
    except Exception as e:
        logger.error(f"获取每日盈亏数据失败: {e}")
        raise HTTPException(status_code=500, detail="获取每日盈亏数据失败")

@trading_router.get("/assets")
async def get_assets(current_user=Depends(get_current_user)):
    """获取资产数据"""
    try:
        logger.info("获取资产数据")
        
        # 从快照服务获取资产数据
        assets = snapshot_service.get_assets()
        
        return {
            "success": True,
            "data": assets
        }
    except Exception as e:
        logger.error(f"获取资产数据失败: {e}")
        raise HTTPException(status_code=500, detail="获取资产数据失败")