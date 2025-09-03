#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化的QMT数据服务
基于分析的QMT项目实现两种数据获取方式：
1. 直接QMT连接获取实时数据
2. 直接查询数据库获取历史数据
"""

import os
import sys
import sqlite3
import logging
from datetime import datetime, date, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
import pandas as pd

logger = logging.getLogger(__name__)

@dataclass
class AssetInfo:
    """资产信息"""
    total_asset: float = 0.0
    available_cash: float = 0.0
    market_value: float = 0.0
    frozen_cash: float = 0.0
    profit_loss: float = 0.0

@dataclass
class PositionInfo:
    """持仓信息"""
    stock_code: str = ""
    stock_name: str = ""
    volume: int = 0
    available_volume: int = 0
    avg_price: float = 0.0
    current_price: float = 0.0
    market_value: float = 0.0
    profit_loss: float = 0.0

@dataclass
class TradeRecord:
    """交易记录"""
    trade_id: str = ""
    trade_time: str = ""
    stock_code: str = ""
    stock_name: str = ""
    action: str = ""  # 买入/卖出
    price: float = 0.0
    volume: int = 0
    amount: float = 0.0
    strategy_name: str = ""

class QMTConnector:
    """简化的QMT连接器"""
    
    _instance = None
    _initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not self._initialized:
            self.xt_trader = None
            self.account = None
            self.connected = False
            
            # 从配置获取QMT路径和账户信息
            self.trader_path = os.getenv('QMT_TRADER_PATH', "D:/国金QMT交易端模拟/userdata_mini")
            self.account_id = os.getenv('QMT_ACCOUNT_ID', "55004211")
            import random
            self.session_id = random.randint(10000000, 99999999)  # 随机session_id
            QMTConnector._initialized = True
    
    def connect(self) -> bool:
        """连接QMT"""
        try:
            # 动态导入，避免QMT未安装时报错
            from xtquant.xttrader import XtQuantTrader
            from xtquant.xttype import StockAccount
            import xtquant.xtconstant as xtconstant
            
            logger.info(f"正在连接QMT，路径: {self.trader_path}")
            
            self.xt_trader = XtQuantTrader(self.trader_path, self.session_id)
            self.account = StockAccount(self.account_id)  # 不指定account_type参数
            
            # 启动连接
            self.xt_trader.start()
            result = self.xt_trader.connect()
            
            if result == 0:
                # 订阅账户
                sub_result = self.xt_trader.subscribe(self.account)
                if sub_result == 0:
                    self.connected = True
                    logger.info("QMT连接成功")
                    return True
                else:
                    logger.error(f"QMT账户订阅失败: {sub_result}")
            else:
                logger.error(f"QMT连接失败: {result}")
                
        except ImportError:
            logger.error("QMT模块未安装，无法连接")
        except Exception as e:
            logger.error(f"QMT连接异常: {e}")
            
        return False
    
    def get_balance(self) -> Optional[AssetInfo]:
        """获取资产信息"""
        if not self.connected or not self.xt_trader:
            return None
            
        try:
            asset = self.xt_trader.query_stock_asset(self.account)
            if asset:
                return AssetInfo(
                    total_asset=float(asset.total_asset),
                    available_cash=float(asset.cash),
                    market_value=float(asset.market_value),
                    frozen_cash=float(asset.frozen_cash),
                    profit_loss=float(asset.total_asset - asset.cash - asset.market_value)
                )
        except Exception as e:
            logger.error(f"获取资产信息失败: {e}")
            
        return None
    
    def get_positions(self) -> List[PositionInfo]:
        """获取持仓信息"""
        if not self.connected or not self.xt_trader:
            return []
            
        try:
            positions = self.xt_trader.query_stock_positions(self.account)
            if not positions:
                return []
                
            position_list = []
            for pos in positions:
                stock_code = self._adjust_stock_code(pos.stock_code)
                position_info = PositionInfo(
                    stock_code=stock_code,
                    stock_name=self._get_stock_name(stock_code),
                    volume=int(pos.volume),
                    available_volume=int(pos.can_use_volume),
                    avg_price=float(pos.open_price),
                    current_price=self._get_current_price(stock_code),
                    market_value=float(pos.market_value),
                    profit_loss=float(pos.unrealized_pnl) if hasattr(pos, 'unrealized_pnl') else 0.0
                )
                position_list.append(position_info)
                
            return position_list
            
        except Exception as e:
            logger.error(f"获取持仓信息失败: {e}")
            return []
    
    def _adjust_stock_code(self, stock_code: str) -> str:
        """调整股票代码格式"""
        if '.' in stock_code:
            return stock_code
        if stock_code.startswith('60') or stock_code.startswith('68'):
            return f"{stock_code}.SH"
        else:
            return f"{stock_code}.SZ"
    
    def _get_stock_name(self, stock_code: str) -> str:
        """获取股票名称（简化实现）"""
        # 这里可以从行情数据或数据库获取股票名称
        return stock_code  # 暂时返回代码
    
    def _get_current_price(self, stock_code: str) -> float:
        """获取当前价格"""
        try:
            from xtquant import xtdata
            data = xtdata.get_full_tick([stock_code])
            if stock_code in data and data[stock_code] and 'lastPrice' in data[stock_code]:
                return float(data[stock_code]['lastPrice'])
        except:
            pass
        return 0.0

class QMTDatabase:
    """QMT数据库查询器"""
    
    def __init__(self):
        self.db_path = os.getenv('QMT_DATABASE_PATH', 'D:/qmt-demo3/data/trade_data.db')
    
    def get_trades(self, stock_code: str = None, start_date: str = None, end_date: str = None) -> List[TradeRecord]:
        """查询交易记录"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            
            sql = """
                SELECT 
                    traded_id as trade_id,
                    traded_datetime as trade_time,
                    stock_code,
                    CASE 
                        WHEN order_type = 23 THEN '买入'
                        WHEN order_type = 24 THEN '卖出'
                        ELSE '未知'
                    END as action,
                    traded_price as price,
                    traded_volume as volume,
                    traded_amount as amount,
                    strategy_name
                FROM stock_trades 
                WHERE 1=1
            """
            
            params = []
            
            if stock_code:
                sql += " AND stock_code = ?"
                params.append(stock_code)
                
            if start_date:
                sql += " AND DATE(traded_datetime) >= ?"
                params.append(start_date)
                
            if end_date:
                sql += " AND DATE(traded_datetime) <= ?"
                params.append(end_date)
                
            sql += " ORDER BY traded_time DESC LIMIT 1000"
            
            cursor = conn.execute(sql, params)
            trades = []
            
            for row in cursor.fetchall():
                trade = TradeRecord(
                    trade_id=row['trade_id'],
                    trade_time=row['trade_time'],
                    stock_code=row['stock_code'],
                    stock_name=self._get_stock_name(row['stock_code']),
                    action=row['action'],
                    price=float(row['price']),
                    volume=int(row['volume']),
                    amount=float(row['amount']),
                    strategy_name=row['strategy_name'] or ''
                )
                trades.append(trade)
                
            conn.close()
            logger.debug(f"查询到交易记录 {len(trades)} 条")
            return trades
            
        except Exception as e:
            logger.error(f"查询交易记录失败: {e}")
            return []
    
    def get_daily_summary(self, trade_date: str = None) -> List[Dict[str, Any]]:
        """获取每日汇总"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            
            # 判断查询当日还是历史数据
            today = date.today().isoformat()
            table_name = 'today_summary_unit' if trade_date == today else 'his_summary_unit'
            
            sql = f"""
                SELECT 
                    trade_date,
                    stock_code,
                    strategy_name,
                    total_volume,
                    total_amount,
                    avg_price,
                    trade_count,
                    first_trade_datetime,
                    last_trade_datetime
                FROM {table_name}
            """
            
            params = []
            if trade_date:
                sql += " WHERE trade_date = ?"
                params.append(trade_date)
            
            sql += " ORDER BY total_amount DESC"
            
            cursor = conn.execute(sql, params)
            results = [dict(row) for row in cursor.fetchall()]
            conn.close()
            
            logger.debug(f"查询到汇总记录 {len(results)} 条")
            return results
            
        except Exception as e:
            logger.error(f"查询每日汇总失败: {e}")
            return []
    
    def get_today_trades(self) -> List[TradeRecord]:
        """获取当日交易"""
        today = date.today().isoformat()
        return self.get_trades(start_date=today, end_date=today)
    
    def _get_stock_name(self, stock_code: str) -> str:
        """获取股票名称（从数据库或缓存）"""
        # 这里可以实现股票名称查询逻辑
        return stock_code  # 暂时返回代码

class SimpleQMTService:
    """简化的QMT数据服务 - 混合模式"""
    
    def __init__(self):
        self.qmt_connector = QMTConnector()
        self.qmt_database = QMTDatabase()
        self._connection_attempt = False
        
        # 启动时尝试连接QMT
        try:
            self._try_connect_qmt()
            logger.info("QMT服务初始化完成")
        except Exception as e:
            logger.warning(f"QMT初始化连接失败: {e}")
    
    def _try_connect_qmt(self):
        """尝试连接QMT"""
        try:
            # 重新创建连接器实例以确保使用最新配置
            if not self.qmt_connector.connected:
                self.qmt_connector = QMTConnector()
                return self.qmt_connector.connect()
            return True
        except Exception as e:
            logger.error(f"QMT连接失败: {e}")
            return False
    
    def get_dashboard_data(self) -> Dict[str, Any]:
        """获取仪表板数据 - 混合实时和历史数据"""
        dashboard_data = {}
        
        # 强制尝试获取实时资产数据
        qmt_connected = False
        try:
            # 如果未连接，尝试重新创建连接器
            if not self.qmt_connector.connected:
                logger.info("QMT未连接，尝试重新连接...")
                self.qmt_connector = QMTConnector()
                qmt_connected = self.qmt_connector.connect()
            else:
                qmt_connected = True
                
            if qmt_connected:
                asset_info = self.qmt_connector.get_balance()
                if asset_info:
                    dashboard_data.update({
                        'totalAssets': asset_info.total_asset,
                        'availableCash': asset_info.available_cash,
                        'marketValue': asset_info.market_value,
                        'frozenCash': asset_info.frozen_cash,
                        'profitLoss': asset_info.profit_loss
                    })
                    logger.info("成功获取QMT资产数据")
                else:
                    logger.warning("QMT连接成功但未获取到资产数据")
            else:
                logger.warning("QMT连接失败")
        except Exception as e:
            logger.error(f"获取QMT资产数据异常: {e}")
            qmt_connected = False
        
        # 获取当日交易数据
        today_trades = self.qmt_database.get_today_trades()
        
        # 计算当日统计
        today_pnl = 0.0
        today_trade_count = len(today_trades)
        today_trade_amount = sum(trade.amount for trade in today_trades)
        
        # 买入卖出分别统计
        buy_amount = sum(trade.amount for trade in today_trades if trade.action == '买入')
        sell_amount = sum(trade.amount for trade in today_trades if trade.action == '卖出')
        
        dashboard_data.update({
            'todayPnL': today_pnl,
            'todayTradeCount': today_trade_count,
            'todayTradeAmount': today_trade_amount,
            'todayBuyAmount': buy_amount,
            'todaySellAmount': sell_amount,
            'connectionStatus': {
                'qmt_connected': qmt_connected,
                'database_available': os.path.exists(self.qmt_database.db_path)
            }
        })
        
        return dashboard_data
    
    def get_positions(self) -> List[Dict[str, Any]]:
        """获取持仓数据"""
        positions = []
        
        if self._try_connect_qmt():
            position_list = self.qmt_connector.get_positions()
            for pos in position_list:
                positions.append({
                    'stockCode': pos.stock_code,
                    'stockName': pos.stock_name,
                    'volume': pos.volume,
                    'availableVolume': pos.available_volume,
                    'avgPrice': pos.avg_price,
                    'currentPrice': pos.current_price,
                    'marketValue': pos.market_value,
                    'profitLoss': pos.profit_loss,
                    'profitLossRatio': pos.profit_loss / pos.market_value if pos.market_value > 0 else 0
                })
        
        return positions
    
    def get_trades(self, stock_code: str = None, days: int = 30) -> List[Dict[str, Any]]:
        """获取交易记录"""
        end_date = date.today().isoformat()
        start_date = (date.today() - timedelta(days=days)).isoformat()
        
        trade_list = self.qmt_database.get_trades(
            stock_code=stock_code, 
            start_date=start_date, 
            end_date=end_date
        )
        
        trades = []
        for trade in trade_list:
            trades.append({
                'tradeId': trade.trade_id,
                'tradeTime': trade.trade_time,
                'stockCode': trade.stock_code,
                'stockName': trade.stock_name,
                'action': trade.action,
                'price': trade.price,
                'volume': trade.volume,
                'amount': trade.amount,
                'strategyName': trade.strategy_name
            })
        
        return trades
    
    def get_daily_summary(self, days: int = 30) -> List[Dict[str, Any]]:
        """获取每日汇总"""
        summaries = []
        
        # 获取最近几天的汇总数据
        for i in range(days):
            target_date = (date.today() - timedelta(days=i)).isoformat()
            daily_data = self.qmt_database.get_daily_summary(target_date)
            
            if daily_data:
                daily_summary = {
                    'date': target_date,
                    'totalAmount': sum(item['total_amount'] for item in daily_data),
                    'tradeCount': sum(item['trade_count'] for item in daily_data),
                    'stockCount': len(daily_data),
                    'details': daily_data
                }
                summaries.append(daily_summary)
        
        return summaries
    
    def force_reinitialize(self):
        """强制重新初始化连接"""
        logger.info("检查并强制更新QMT连接状态...")
        
        try:
            # 如果当前连接器已连接，直接返回True
            if self.qmt_connector.connected:
                logger.info("QMT连接器已连接，直接使用现有连接")
                return True
            
            # 如果未连接，尝试重新连接
            result = self._try_connect_qmt()
            logger.info(f"连接结果: {result}")
            return result
        except Exception as e:
            logger.error(f"连接检查失败: {e}")
            return False

# 全局服务实例
simple_qmt_service = SimpleQMTService()