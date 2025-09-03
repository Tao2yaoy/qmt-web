#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
QMT数据服务层 - 复用qmt-demo3项目的数据查询能力
通过导入QMT项目的核心模块，获取实时的资产、持仓、成交数据
"""

import sys
import os
import logging
import json
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, date, timedelta
from dataclasses import dataclass, asdict

# 配置日志
logger = logging.getLogger(__name__)

@dataclass
class AssetInfo:
    """资产信息"""
    total_asset: float = 0.0           # 总资产
    available_cash: float = 0.0        # 可用资金
    market_value: float = 0.0          # 持仓市值
    frozen_cash: float = 0.0           # 冻结资金
    profit_loss: float = 0.0           # 浮动盈亏
    profit_loss_ratio: float = 0.0     # 盈亏比例

@dataclass  
class PositionInfo:
    """持仓信息"""
    stock_code: str = ""               # 股票代码
    stock_name: str = ""               # 股票名称
    volume: int = 0                    # 持仓数量
    available_volume: int = 0          # 可卖数量
    avg_price: float = 0.0             # 平均成本
    current_price: float = 0.0         # 当前价格
    market_value: float = 0.0          # 持仓市值
    profit_loss: float = 0.0           # 浮动盈亏
    profit_loss_ratio: float = 0.0     # 盈亏比例
    update_time: str = ""              # 更新时间

@dataclass
class TradeRecord:
    """交易记录"""
    trade_id: str = ""                 # 交易ID
    trade_time: str = ""               # 交易时间
    stock_code: str = ""               # 股票代码
    stock_name: str = ""               # 股票名称
    action: str = ""                   # 买卖方向 (买入/卖出)
    price: float = 0.0                 # 成交价格
    volume: int = 0                    # 成交数量
    amount: float = 0.0                # 成交金额
    commission: float = 0.0            # 手续费
    source: str = ""                   # 来源策略

@dataclass
class DailySummary:
    """每日汇总"""
    trade_date: str = ""               # 交易日期
    total_asset: float = 0.0           # 总资产
    available_cash: float = 0.0        # 可用资金
    market_value: float = 0.0          # 持仓市值
    daily_pnl: float = 0.0             # 当日盈亏
    daily_return: float = 0.0          # 当日收益率
    total_trades: int = 0              # 交易笔数
    trade_amount: float = 0.0          # 交易金额

class QMTDataService:
    """QMT数据服务 - 复用qmt-demo3项目的数据查询功能"""
    
    def __init__(self, qmt_project_path: str = None):
        """
        初始化QMT数据服务
        
        Args:
            qmt_project_path: QMT项目根目录路径，默认从环境变量获取
        """
        # 获取QMT项目路径
        self.qmt_project_path = qmt_project_path or os.getenv('QMT_PROJECT_PATH', 'D:/qmt-demo3')
        self.qmt_path = Path(self.qmt_project_path)
        
        # QMT组件(延迟初始化)
        self._trader = None
        self._data_manager = None
        self._summary_manager = None
        self._capital_manager = None
        self._config = None
        
        # 初始化状态
        self._initialized = False
        self._last_update_time = None
        
        logger.info(f"QMT数据服务初始化，项目路径: {self.qmt_project_path}")
    
    def _add_qmt_path(self) -> bool:
        """将QMT项目路径添加到Python路径"""
        try:
            if not self.qmt_path.exists():
                logger.error(f"QMT项目路径不存在: {self.qmt_project_path}")
                return False
            
            # 添加QMT项目根路径到Python路径
            qmt_root = str(self.qmt_path.absolute())
            if qmt_root not in sys.path:
                sys.path.insert(0, qmt_root)
                logger.info(f"已添加QMT项目路径到Python路径: {qmt_root}")
            
            return True
            
        except Exception as e:
            logger.error(f"添加QMT项目路径失败: {e}")
            return False
    
    def _load_qmt_config(self) -> Dict[str, Any]:
        """加载QMT项目配置"""
        try:
            config_path = self.qmt_path / "config" / "config.json"
            if config_path.exists():
                with open(config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                logger.info("✅ QMT配置加载成功")
                return config
            else:
                logger.warning(f"QMT配置文件不存在: {config_path}")
                return {}
        except Exception as e:
            logger.error(f"加载QMT配置失败: {e}")
            return {}
    
    def initialize(self) -> bool:
        """初始化QMT数据服务"""
        try:
            if self._initialized:
                return True
            
            # 添加QMT项目路径
            if not self._add_qmt_path():
                return False
            
            # 加载QMT配置
            self._config = self._load_qmt_config()
            
            # 初始化路径管理
            logger.info("正在初始化QMT模块路径...")
            from src.utils.init_paths import initialize_paths
            initialize_paths()
            
            # 导入QMT核心模块
            logger.info("正在导入QMT核心模块...")
            
            # 导入交易器
            from src.core.trader import EasyQMTTrader
            self._trader = EasyQMTTrader(self._config)
            
            # 尝试连接QMT，但不强制要求成功
            try:
                self._trader.connect()
                logger.info("✅ QMT交易器连接成功")
            except Exception as e:
                logger.warning(f"⚠️ QMT交易器连接失败，使用离线模式: {e}")
            
            # 导入数据管理器
            try:
                from src.core.simple_data_manager import SimpleDataManager
                self._data_manager = SimpleDataManager()
                logger.info("✅ 数据管理器初始化成功")
            except Exception as e:
                logger.warning(f"⚠️ 数据管理器初始化失败: {e}")
            
            # 导入汇总管理器
            try:
                if hasattr(self._trader, 'get_summary_manager'):
                    self._summary_manager = self._trader.get_summary_manager()
                    logger.info("✅ 汇总管理器初始化成功")
            except Exception as e:
                logger.warning(f"⚠️ 汇总管理器初始化失败: {e}")
            
            # 导入资金管理器  
            try:
                from src.trading.capital_manager import CapitalManager
                capital_config = self._config.get('capital', {})
                if capital_config.get('enabled', False):
                    self._capital_manager = CapitalManager(self._config)
                    logger.info("✅ 资金管理器初始化成功")
            except Exception as e:
                logger.warning(f"⚠️ 资金管理器初始化失败: {e}")
            
            self._initialized = True
            self._last_update_time = datetime.now()
            logger.info("🎉 QMT数据服务初始化完成")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ QMT数据服务初始化失败: {e}")
            return False
    
    def get_asset_info(self) -> AssetInfo:
        """获取资产信息"""
        try:
            if not self._initialized:
                if not self.initialize():
                    return AssetInfo()
            
            if not self._trader:
                logger.warning("交易器未初始化，返回空资产信息")
                return AssetInfo()
            
            # 获取资金信息
            balance_info = self._trader.balance()
            
            if not balance_info:
                logger.warning("无法获取资金信息")
                return AssetInfo()
            
            # 获取持仓信息计算市值
            positions = self._trader.position()
            total_market_value = 0.0
            total_profit_loss = 0.0
            
            if positions:
                for pos in positions:
                    market_value = pos.get('market_value', 0) or 0
                    pnl = pos.get('unrealized_pnl', 0) or 0
                    total_market_value += market_value
                    total_profit_loss += pnl
            
            # 构造资产信息
            asset_info = AssetInfo(
                total_asset=balance_info.get('total_asset', 0) or 0,
                available_cash=balance_info.get('cash', 0) or 0,
                market_value=total_market_value,
                frozen_cash=balance_info.get('frozen', 0) or 0,
                profit_loss=total_profit_loss,
                profit_loss_ratio=total_profit_loss / balance_info.get('total_asset', 1) if balance_info.get('total_asset', 0) > 0 else 0
            )
            
            logger.debug(f"获取资产信息成功: 总资产={asset_info.total_asset}")
            return asset_info
            
        except Exception as e:
            logger.error(f"获取资产信息失败: {e}")
            return AssetInfo()
    
    def get_positions(self) -> List[PositionInfo]:
        """获取持仓信息列表"""
        try:
            if not self._initialized:
                if not self.initialize():
                    return []
            
            if not self._trader:
                return []
            
            # 获取持仓数据
            positions = self._trader.position()
            if not positions:
                return []
            
            position_list = []
            
            for pos in positions:
                # 获取股票名称
                stock_code = pos.get('stock_code', '')
                stock_name = self._get_stock_name(stock_code)
                
                # 获取当前价格
                current_price = self._get_current_price(stock_code)
                
                position_info = PositionInfo(
                    stock_code=stock_code,
                    stock_name=stock_name,
                    volume=pos.get('volume', 0) or 0,
                    available_volume=pos.get('can_use_volume', 0) or 0,
                    avg_price=pos.get('avg_price', 0) or 0,
                    current_price=current_price,
                    market_value=pos.get('market_value', 0) or 0,
                    profit_loss=pos.get('unrealized_pnl', 0) or 0,
                    profit_loss_ratio=(pos.get('unrealized_pnl', 0) or 0) / (pos.get('market_value', 1) or 1),
                    update_time=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                )
                
                position_list.append(position_info)
            
            logger.debug(f"获取持仓信息成功，持仓数量: {len(position_list)}")
            return position_list
            
        except Exception as e:
            logger.error(f"获取持仓信息失败: {e}")
            return []
    
    def get_trade_records(self, start_date: date = None, end_date: date = None) -> List[TradeRecord]:
        """获取交易记录"""
        try:
            if not self._initialized:
                if not self.initialize():
                    return []
            
            if not self._trader:
                return []
            
            # 设置默认日期范围
            if not end_date:
                end_date = date.today()
            if not start_date:
                start_date = end_date - timedelta(days=30)  # 默认最近30天
            
            # 获取交易记录
            trades = self._trader.get_trades(start_date, end_date)
            if not trades:
                return []
            
            trade_list = []
            
            for trade in trades:
                # 获取股票名称
                stock_code = trade.get('stock_code', '')
                stock_name = self._get_stock_name(stock_code)
                
                trade_record = TradeRecord(
                    trade_id=trade.get('trade_id', ''),
                    trade_time=trade.get('trade_time', ''),
                    stock_code=stock_code,
                    stock_name=stock_name,
                    action=trade.get('action', ''),
                    price=trade.get('price', 0) or 0,
                    volume=trade.get('volume', 0) or 0,
                    amount=trade.get('amount', 0) or 0,
                    commission=trade.get('commission', 0) or 0,
                    source=trade.get('source', 'unknown')
                )
                
                trade_list.append(trade_record)
            
            logger.debug(f"获取交易记录成功，记录数量: {len(trade_list)}")
            return trade_list
            
        except Exception as e:
            logger.error(f"获取交易记录失败: {e}")
            return []
    
    def get_daily_summary(self, target_date: date = None) -> DailySummary:
        """获取每日汇总信息"""
        try:
            if not self._initialized:
                if not self.initialize():
                    return DailySummary()
            
            if not target_date:
                target_date = date.today()
            
            # 从汇总管理器获取数据
            if self._summary_manager:
                summary_data = self._summary_manager.get_daily_summary(target_date)
                if summary_data:
                    return DailySummary(
                        trade_date=target_date.isoformat(),
                        total_asset=summary_data.get('total_cost', 0) or 0,
                        available_cash=summary_data.get('available_cash', 0) or 0,
                        market_value=summary_data.get('market_value', 0) or 0,
                        daily_pnl=summary_data.get('total_pnl', 0) or 0,
                        daily_return=summary_data.get('return_rate', 0) or 0,
                        total_trades=summary_data.get('trade_count', 0) or 0,
                        trade_amount=summary_data.get('trade_amount', 0) or 0
                    )
            
            # 如果汇总管理器没有数据，从基础数据计算
            asset_info = self.get_asset_info()
            trades = self.get_trade_records(target_date, target_date)
            
            daily_pnl = sum(trade.profit_loss for trade in trades if hasattr(trade, 'profit_loss'))
            total_trades = len(trades)
            trade_amount = sum(trade.amount for trade in trades)
            
            return DailySummary(
                trade_date=target_date.isoformat(),
                total_asset=asset_info.total_asset,
                available_cash=asset_info.available_cash,
                market_value=asset_info.market_value,
                daily_pnl=daily_pnl,
                daily_return=daily_pnl / asset_info.total_asset if asset_info.total_asset > 0 else 0,
                total_trades=total_trades,
                trade_amount=trade_amount
            )
            
        except Exception as e:
            logger.error(f"获取每日汇总失败: {e}")
            return DailySummary()
    
    def _get_stock_name(self, stock_code: str) -> str:
        """获取股票名称"""
        try:
            if self._data_manager:
                stock_info = self._data_manager.get_stock_info(stock_code)
                if stock_info and 'name' in stock_info:
                    return stock_info['name']
            return stock_code
        except Exception:
            return stock_code
    
    def _get_current_price(self, stock_code: str) -> float:
        """获取股票当前价格"""
        try:
            if self._data_manager:
                price = self._data_manager.get_latest_price(stock_code)
                return float(price) if price else 0.0
            return 0.0
        except Exception:
            return 0.0
    
    def get_capital_info(self) -> Dict[str, Any]:
        """获取资金份额管理信息"""
        try:
            if not self._capital_manager:
                return {}
            
            capital_info = self._capital_manager.get_capital_info()
            return capital_info or {}
            
        except Exception as e:
            logger.error(f"获取资金份额信息失败: {e}")
            return {}
    
    def is_market_open(self) -> bool:
        """检查市场是否开放"""
        try:
            now = datetime.now()
            current_time = now.time()
            
            # A股交易时间: 9:30-11:30, 13:00-15:00
            morning_start = datetime.strptime("09:30", "%H:%M").time()
            morning_end = datetime.strptime("11:30", "%H:%M").time()
            afternoon_start = datetime.strptime("13:00", "%H:%M").time()
            afternoon_end = datetime.strptime("15:00", "%H:%M").time()
            
            # 检查是否是工作日
            is_weekday = now.weekday() < 5
            
            # 检查是否在交易时间内
            is_trading_time = (
                (morning_start <= current_time <= morning_end) or
                (afternoon_start <= current_time <= afternoon_end)
            )
            
            return is_weekday and is_trading_time
            
        except Exception as e:
            logger.error(f"检查市场状态失败: {e}")
            return False
    
    def get_connection_status(self) -> Dict[str, Any]:
        """获取连接状态"""
        return {
            'initialized': self._initialized,
            'trader_connected': bool(self._trader and hasattr(self._trader, 'session_id')),
            'data_manager_ready': bool(self._data_manager),
            'summary_manager_ready': bool(self._summary_manager),
            'capital_manager_ready': bool(self._capital_manager),
            'last_update_time': self._last_update_time.isoformat() if self._last_update_time else None,
            'qmt_project_path': str(self.qmt_project_path)
        }
    
    def refresh_data(self) -> bool:
        """刷新数据连接"""
        try:
            logger.info("正在刷新QMT数据连接...")
            
            # 重新连接交易器
            if self._trader:
                self._trader.connect()
            
            self._last_update_time = datetime.now()
            logger.info("✅ QMT数据连接刷新成功")
            return True
            
        except Exception as e:
            logger.error(f"刷新QMT数据连接失败: {e}")
            return False

# 全局QMT数据服务实例
qmt_data_service = QMTDataService()

# 导出数据类和服务
__all__ = [
    'QMTDataService', 
    'qmt_data_service',
    'AssetInfo',
    'PositionInfo', 
    'TradeRecord',
    'DailySummary'
]