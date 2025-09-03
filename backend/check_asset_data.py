#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sqlite3
import os

def check_asset_snapshots():
    db_path = "D:/qmt-demo3/data/snapshots.db"
    
    if not os.path.exists(db_path):
        print(f"数据库不存在: {db_path}")
        return
    
    try:
        with sqlite3.connect(db_path) as conn:
            # 检查表结构
            print("=== 资产快照表结构 ===")
            cursor = conn.execute("PRAGMA table_info(asset_snapshots)")
            columns = cursor.fetchall()
            for col in columns:
                print(f"{col[1]} ({col[2]})")
            
            print("\n=== 最新资产快照数据 ===")
            # 获取最新的一条记录
            cursor = conn.execute("""
                SELECT 
                    trade_date,
                    cash_1, frozen_cash_1, market_value_1, total_asset_1, position_count_1, check_time_1,
                    cash_3, frozen_cash_3, market_value_3, total_asset_3, position_count_3, check_time_3
                FROM asset_snapshots 
                ORDER BY trade_date DESC 
                LIMIT 1
            """)
            row = cursor.fetchone()
            
            if row:
                print(f"交易日期: {row[0]}")
                print(f"时间点1 (盘中): 现金={row[1]}, 冻结资金={row[2]}, 持仓市值={row[3]}, 总资产={row[4]}, 持仓数={row[5]}, 时间={row[6]}")
                print(f"时间点3 (盘后): 现金={row[7]}, 冻结资金={row[8]}, 持仓市值={row[9]}, 总资产={row[10]}, 持仓数={row[11]}, 时间={row[12]}")
                
                # 计算资金占用率
                if row[10] and row[10] > 0:  # total_asset_3
                    market_value_3 = row[9] if row[9] else 0  # market_value_3
                    frozen_cash_3 = row[8] if row[8] else 0   # frozen_cash_3
                    occupied_funds = market_value_3 + frozen_cash_3
                    fund_utilization_rate = occupied_funds / row[10]
                    print(f"\n资金占用率计算:")
                    print(f"  占用资金 = 持仓市值({market_value_3}) + 冻结资金({frozen_cash_3}) = {occupied_funds}")
                    print(f"  总资产 = {row[10]}")
                    print(f"  资金占用率 = {occupied_funds} / {row[10]} = {fund_utilization_rate:.4f} ({fund_utilization_rate*100:.2f}%)")
                else:
                    print(f"\n无法计算资金占用率: 时间点3总资产为 {row[10]}")
            else:
                print("没有找到资产快照数据")
                
    except Exception as e:
        print(f"查询失败: {e}")

if __name__ == "__main__":
    check_asset_snapshots()