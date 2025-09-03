#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快照数据服务 - 从snapshots.db获取资产和持仓数据
替换原有的QMT实时连接，改为从数据库快照获取数据
"""

import os
import sqlite3
import logging
from datetime import datetime, date
from typing import Dict, List, Optional, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class AssetSnapshot:
    """资产快照"""
    total_asset: float = 0.0
    available_cash: float = 0.0
    market_value: float = 0.0
    frozen_cash: float = 0.0
    position_count: int = 0
    check_time: str = ""

@dataclass
class PositionSnapshot:
    """持仓快照"""
    stock_code: str = ""
    volume: int = 0
    can_use_volume: int = 0
    open_price: float = 0.0
    market_value: float = 0.0
    last_price: float = 0.0
    float_profit: float = 0.0
    profit_rate: float = 0.0
    check_time: str = ""

class SnapshotService:
    """快照数据服务"""
    
    def __init__(self):
        self.db_path = "D:/qmt-demo3/data/snapshots.db"
        self.trade_data_path = "D:/qmt-demo3/data/trade_data.db"
        
        # 检查数据库是否存在
        if not os.path.exists(self.db_path):
            logger.error(f"快照数据库不存在: {self.db_path}")
            raise FileNotFoundError(f"快照数据库不存在: {self.db_path}")
        
        logger.info("快照数据服务初始化完成")
    
    def get_latest_asset_snapshot(self, time_point: int = 1) -> Optional[AssetSnapshot]:
        """
        获取最新资产快照
        
        Args:
            time_point: 时间点 (1, 2, 3对应check_time_1, check_time_2, check_time_3)
            
        Returns:
            资产快照数据
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                # 获取最新日期的资产快照
                query = f"""
                    SELECT 
                        cash_{time_point} as cash,
                        frozen_cash_{time_point} as frozen_cash,
                        market_value_{time_point} as market_value,
                        total_asset_{time_point} as total_asset,
                        position_count_{time_point} as position_count,
                        check_time_{time_point} as check_time
                    FROM asset_snapshots 
                    WHERE trade_date = (SELECT MAX(trade_date) FROM asset_snapshots)
                    AND cash_{time_point} IS NOT NULL
                    LIMIT 1
                """
                
                cursor = conn.execute(query)
                row = cursor.fetchone()
                
                if row:
                    snapshot = AssetSnapshot(
                        total_asset=float(row[3] or 0),
                        available_cash=float(row[0] or 0),
                        market_value=float(row[2] or 0),
                        frozen_cash=float(row[1] or 0),
                        position_count=int(row[4] or 0),
                        check_time=str(row[5] or "")
                    )
                    logger.info(f"资产快照详情: 总资产={snapshot.total_asset}, 持仓市值={snapshot.market_value}, 冻结资金={snapshot.frozen_cash}, 可用资金={snapshot.available_cash}")
                    return snapshot
                else:
                    logger.warning(f"未找到时间点{time_point}的资产快照数据")
                    return None
                    
        except Exception as e:
            logger.error(f"获取资产快照失败: {e}")
            return None
    
    def get_latest_position_snapshots(self, time_point: int = 1) -> List[PositionSnapshot]:
        """
        获取最新持仓快照
        
        Args:
            time_point: 时间点 (1, 2, 3)
            
        Returns:
            持仓快照列表
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                # 获取最新日期的持仓快照
                query = f"""
                    SELECT 
                        stock_code,
                        volume_{time_point} as volume,
                        can_use_volume_{time_point} as can_use_volume,
                        open_price_{time_point} as open_price,
                        market_value_{time_point} as market_value,
                        last_price_{time_point} as last_price,
                        float_profit_{time_point} as float_profit,
                        profit_rate_{time_point} as profit_rate,
                        check_time_{time_point} as check_time
                    FROM position_snapshots 
                    WHERE trade_date = (SELECT MAX(trade_date) FROM position_snapshots)
                    AND volume_{time_point} IS NOT NULL
                    AND volume_{time_point} > 0
                    ORDER BY market_value_{time_point} DESC
                """
                
                cursor = conn.execute(query)
                rows = cursor.fetchall()
                
                positions = []
                for row in rows:
                    positions.append(PositionSnapshot(
                        stock_code=str(row[0]),
                        volume=int(row[1] or 0),
                        can_use_volume=int(row[2] or 0),
                        open_price=float(row[3] or 0),
                        market_value=float(row[4] or 0),
                        last_price=float(row[5] or 0),
                        float_profit=float(row[6] or 0),
                        profit_rate=float(row[7] or 0),
                        check_time=str(row[8] or "")
                    ))
                
                logger.info(f"获取到{len(positions)}个持仓快照")
                return positions
                
        except Exception as e:
            logger.error(f"获取持仓快照失败: {e}")
            return []
    
    def get_today_trades(self):
        """从交易数据库获取当日交易数据"""
        try:
            with sqlite3.connect(self.trade_data_path) as conn:
                conn.row_factory = sqlite3.Row
                
                today = date.today().strftime('%Y-%m-%d')
                
                query = """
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
                    WHERE DATE(traded_datetime) = ?
                    ORDER BY traded_datetime DESC
                """
                
                cursor = conn.execute(query, (today,))
                trades = []
                
                for row in cursor.fetchall():
                    trades.append({
                        'trade_id': row['trade_id'],
                        'trade_time': row['trade_time'],
                        'stock_code': row['stock_code'],
                        'action': row['action'],
                        'price': float(row['price']),
                        'volume': int(row['volume']),
                        'amount': float(row['amount']),
                        'strategy_name': row['strategy_name'] or ''
                    })
                
                logger.info(f"获取到{len(trades)}条当日交易记录")
                return trades
                
        except Exception as e:
            logger.error(f"获取当日交易失败: {e}")
            return []
    
    def get_dashboard_data(self) -> Dict[str, Any]:
        """获取仪表板数据 - 全部从数据库快照获取"""
        
        dashboard_data = {}
        
        # 获取最新资产快照（优先使用时间点1，如果没有则尝试时间点3）
        asset_snapshot = self.get_latest_asset_snapshot(time_point=1)
        if not asset_snapshot:
            asset_snapshot = self.get_latest_asset_snapshot(time_point=3)
        
        # 单独获取盘后数据用于资金占用率计算
        after_hours_snapshot = self.get_latest_asset_snapshot(time_point=3)
        logger.info(f"获取盘后数据结果: {after_hours_snapshot is not None}")
        if after_hours_snapshot:
            logger.info(f"盘后数据详情: 总资产={after_hours_snapshot.total_asset}, 持仓市值={after_hours_snapshot.market_value}, 冻结资金={after_hours_snapshot.frozen_cash}")
        
        if asset_snapshot:
            dashboard_data.update({
                'totalAssets': asset_snapshot.total_asset,
                'availableCash': asset_snapshot.available_cash,
                'marketValue': asset_snapshot.market_value,
                'frozenCash': asset_snapshot.frozen_cash,
                'positionCount': asset_snapshot.position_count,
                'profitLoss': asset_snapshot.total_asset - asset_snapshot.available_cash - asset_snapshot.market_value
            })
            logger.info(f"获取资产快照成功: 总资产{asset_snapshot.total_asset}, 持仓{asset_snapshot.position_count}只")
        else:
            logger.warning("未获取到资产快照，使用默认值")
            dashboard_data.update({
                'totalAssets': 0.0,
                'availableCash': 0.0,
                'marketValue': 0.0,
                'frozenCash': 0.0,
                'positionCount': 0,
                'profitLoss': 0.0
            })
        
        # 获取当日交易数据
        today_trades = self.get_today_trades()
        
        # 计算当日统计
        today_trade_count = len(today_trades)
        today_trade_amount = sum(trade['amount'] for trade in today_trades)
        buy_amount = sum(trade['amount'] for trade in today_trades if trade['action'] == '买入')
        sell_amount = sum(trade['amount'] for trade in today_trades if trade['action'] == '卖出')
        
        # 计算资金占用率 = (持仓市值 + 冻结资金) / 总资产，使用盘后数据
        fund_utilization_rate = 0.0
        if after_hours_snapshot and after_hours_snapshot.total_asset > 0:
            occupied_funds = after_hours_snapshot.market_value + after_hours_snapshot.frozen_cash
            fund_utilization_rate = occupied_funds / after_hours_snapshot.total_asset
            logger.info(f"资金占用率计算(盘后): 持仓市值={after_hours_snapshot.market_value}, 冻结资金={after_hours_snapshot.frozen_cash}, 总资产={after_hours_snapshot.total_asset}, 占用率={fund_utilization_rate:.4f}")
        elif asset_snapshot and asset_snapshot.total_asset > 0:
            # 如果没有盘后数据，使用盘中数据
            occupied_funds = asset_snapshot.market_value + asset_snapshot.frozen_cash
            fund_utilization_rate = occupied_funds / asset_snapshot.total_asset
            logger.info(f"资金占用率计算(盘中): 持仓市值={asset_snapshot.market_value}, 冻结资金={asset_snapshot.frozen_cash}, 总资产={asset_snapshot.total_asset}, 占用率={fund_utilization_rate:.4f}")
        else:
            logger.warning(f"无法计算资金占用率: after_hours_snapshot存在={after_hours_snapshot is not None}, asset_snapshot存在={asset_snapshot is not None}")
        
        dashboard_data.update({
            'todayPnL': 0.0,  # 当日盈亏需要复杂计算，暂时设为0
            'todayTradeCount': today_trade_count,
            'todayTradeAmount': today_trade_amount,
            'todayBuyAmount': buy_amount,
            'todaySellAmount': sell_amount,
            'fundUtilizationRate': fund_utilization_rate,  # 资金占用率
            'connectionStatus': {
                'qmt_connected': True,  # 从数据库获取，视为连接成功
                'database_available': True,
                'data_source': 'snapshot_db'
            }
        })
        
        logger.info(f"仪表板数据获取完成: 交易{today_trade_count}笔, 金额{today_trade_amount:.2f}")
        return dashboard_data
    
    def get_positions(self) -> List[Dict[str, Any]]:
        """获取持仓数据"""
        positions = []
        
        # 获取持仓快照（优先使用时间点1）
        position_snapshots = self.get_latest_position_snapshots(time_point=1)
        if not position_snapshots:
            position_snapshots = self.get_latest_position_snapshots(time_point=3)
        
        for pos in position_snapshots:
            positions.append({
                'stockCode': pos.stock_code,
                'stockName': pos.stock_code,  # 暂时使用代码作为名称
                'volume': pos.volume,
                'availableVolume': pos.can_use_volume,
                'avgPrice': pos.open_price,
                'currentPrice': pos.last_price,
                'marketValue': pos.market_value,
                'profitLoss': pos.float_profit,
                'profitLossRatio': pos.profit_rate,
                'checkTime': pos.check_time
            })
        
        logger.info(f"获取持仓数据完成: {len(positions)}只股票")
        return positions
    
    def get_asset_history(self, days: int = 30) -> List[Dict[str, Any]]:
        """获取历史资产数据用于净值曲线"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            
            # 查询最近N天的资产数据，按时间分组取最新记录
            query = """
            SELECT 
                DATE(check_time_1) as date,
                total_asset,
                available_cash,
                market_value,
                check_time_1 as check_time
            FROM asset_snapshots 
            WHERE check_time_1 IS NOT NULL 
            ORDER BY check_time_1 DESC 
            LIMIT ?
            """
            
            cursor = conn.execute(query, (days,))
            rows = cursor.fetchall()
            
            history = []
            for row in rows:
                history.append({
                    'date': row['date'],
                    'total_asset': float(row['total_asset']) if row['total_asset'] else 0,
                    'available_cash': float(row['available_cash']) if row['available_cash'] else 0,
                    'market_value': float(row['market_value']) if row['market_value'] else 0,
                    'check_time': row['check_time']
                })
            
            conn.close()
            
            # 按日期正序排列（最早的在前面）
            history.reverse()
            
            logger.info(f"获取到 {len(history)} 条历史资产记录")
            return history
            
        except Exception as e:
            logger.error(f"获取历史资产数据失败: {e}")
            return []

    def get_daily_profit_loss(self, days: int = 90) -> List[Dict[str, Any]]:
        """获取每日盈亏数据用于热力图"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                
                # 查询每日的开盘前和收盘后资产数据
                query = """
                SELECT 
                    trade_date,
                    DATE(trade_date) as date,
                    total_asset_1 as morning_asset,
                    total_asset_3 as evening_asset,
                    check_time_1 as morning_time,
                    check_time_3 as evening_time
                FROM asset_snapshots 
                WHERE trade_date >= DATE('now', '-{} days')
                    AND total_asset_1 IS NOT NULL 
                    AND total_asset_3 IS NOT NULL
                    AND total_asset_1 > 0 
                    AND total_asset_3 > 0
                ORDER BY trade_date DESC
                """.format(days)
                
                cursor = conn.execute(query)
                rows = cursor.fetchall()
                
                daily_pnl = []
                for row in rows:
                    morning_asset = float(row['morning_asset'])
                    evening_asset = float(row['evening_asset'])
                    
                    # 计算日内盈亏比例
                    if morning_asset > 0:
                        daily_return = (evening_asset - morning_asset) / morning_asset
                        daily_pnl.append({
                            'date': row['date'],
                            'morning_asset': morning_asset,
                            'evening_asset': evening_asset,
                            'daily_pnl': evening_asset - morning_asset,
                            'daily_return': daily_return,
                            'morning_time': row['morning_time'],
                            'evening_time': row['evening_time']
                        })
                
                # 按日期正序排列
                daily_pnl.reverse()
                
                logger.info(f"获取到 {len(daily_pnl)} 条每日盈亏记录")
                return daily_pnl
                
        except Exception as e:
            logger.error(f"获取每日盈亏数据失败: {e}")
            return []
    
    def get_assets(self) -> Dict[str, Any]:
        """获取资产数据"""
        try:
            # 获取最新资产快照
            asset_snapshot = self.get_latest_asset_snapshot()
            if asset_snapshot:
                return {
                    "totalAssets": asset_snapshot.total_asset,
                    "availableCash": asset_snapshot.available_cash,
                    "marketValue": asset_snapshot.market_value,
                    "frozenCash": asset_snapshot.frozen_cash,
                    "positionCount": asset_snapshot.position_count,
                    "lastUpdateTime": asset_snapshot.check_time
                }
            else:
                return {}
        except Exception as e:
            logger.error(f"获取资产数据失败: {e}")
            return {}

# 全局服务实例
snapshot_service = SnapshotService()