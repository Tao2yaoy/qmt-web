from fastapi import APIRouter, Depends, HTTPException
from app.services.simple_qmt_service import simple_qmt_service
from app.api.auth import get_current_user
import logging

logger = logging.getLogger(__name__)
dashboard_router = APIRouter()

@dashboard_router.get("/overview")
async def get_dashboard_overview(current_user = Depends(get_current_user)):
    """获取仪表板概览数据"""
    try:
        # 获取核心数据
        dashboard_data = simple_qmt_service.get_dashboard_data()
        positions = simple_qmt_service.get_positions()
        
        # 计算衍生数据
        total_positions = len(positions)
        total_market_value = sum(pos.get('marketValue', 0) for pos in positions)
        
        # 构造响应数据
        overview_data = {
            # 资产数据
            'totalAssets': dashboard_data.get('totalAssets', 0),
            'availableCash': dashboard_data.get('availableCash', 0),
            'marketValue': dashboard_data.get('marketValue', total_market_value),
            'profitLoss': dashboard_data.get('profitLoss', 0),
            
            # 交易数据
            'todayPnL': dashboard_data.get('todayPnL', 0),
            'todayTradeCount': dashboard_data.get('todayTradeCount', 0),
            'todayTradeAmount': dashboard_data.get('todayTradeAmount', 0),
            
            # 持仓数据
            'positionCount': total_positions,
            'todayBuyAmount': dashboard_data.get('todayBuyAmount', 0),
            'todaySellAmount': dashboard_data.get('todaySellAmount', 0),
            
            # 连接状态
            'connectionStatus': dashboard_data.get('connectionStatus', {
                'qmt_connected': False,
                'database_available': False
            })
        }
        
        return {
            "success": True,
            "data": overview_data
        }
        
    except Exception as e:
        logger.error(f"获取仪表板概览失败: {e}")
        
        # 返回默认数据，避免前端错误
        default_data = {
            'totalAssets': 0,
            'availableCash': 0,
            'marketValue': 0,
            'profitLoss': 0,
            'todayPnL': 0,
            'todayTradeCount': 0,
            'todayTradeAmount': 0,
            'positionCount': 0,
            'todayBuyAmount': 0,
            'todaySellAmount': 0,
            'connectionStatus': {
                'qmt_connected': False,
                'database_available': False
            }
        }
        
        return {
            "success": True,
            "data": default_data,
            "message": "数据获取失败，显示默认数据"
        }