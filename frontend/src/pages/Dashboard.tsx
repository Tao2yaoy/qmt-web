import React, { useState, useEffect, useMemo } from 'react';
import { Layout, Card, Row, Col, Statistic, Button, Alert, Typography, Tag, Table, Tabs, DatePicker, Space } from 'antd';
import { Column, Line } from '@ant-design/plots';
import { 
  DashboardOutlined, 
  TrophyOutlined, 
  DollarOutlined, 
  LogoutOutlined,
  ReloadOutlined
} from '@ant-design/icons';
import { useAuth } from '../contexts/AuthContext';
import { apiService } from '../services/api';
// @ts-ignore
import CalendarHeatmap from 'react-calendar-heatmap';
import 'react-calendar-heatmap/dist/styles.css';

const { Header, Content } = Layout;
const { Title } = Typography;

const Dashboard: React.FC = () => {
  const { user, logout } = useAuth();
  const [loading, setLoading] = useState(false);
  const [logoutLoading, setLogoutLoading] = useState(false);
  const [error, setError] = useState<string>('');
  const [dashboardData, setDashboardData] = useState<any>({});
  const [positions, setPositions] = useState<any[]>([]);
  const [trades, setTrades] = useState<any[]>([]);
  const [apiStatus, setApiStatus] = useState<'online' | 'offline'>('offline');
  const [lastUpdateTime, setLastUpdateTime] = useState<string>('');
  const [assetHistory, setAssetHistory] = useState<any[]>([]);
  const [dateFilter, setDateFilter] = useState<[string, string] | null>(null);
  const [dailyPnlData, setDailyPnlData] = useState<any[]>([]);

  const fetchDashboardData = async () => {
    setLoading(true);
    setError('');
    
    try {
      // 检查API健康状态
      await apiService.healthCheck();
      setApiStatus('online');
      
      // 获取仪表板数据（交易数据）
      const result = await apiService.getDashboardData();
      if (result.success) {
        let data = { ...result.data };
        
        // 同时获取持仓和交易数据
        try {
          const [positionsRes, tradesRes] = await Promise.all([
            fetch('/api/trading/positions', {
              headers: { 'Authorization': `Bearer ${localStorage.getItem('access_token')}` }
            }),
            fetch('/api/trading/trades', {
              headers: { 'Authorization': `Bearer ${localStorage.getItem('access_token')}` }
            })
          ]);
          
          if (positionsRes.ok) {
            const posData = await positionsRes.json();
            if (posData.success) setPositions(posData.data || []);
          }
          
          if (tradesRes.ok) {
            const tradeData = await tradesRes.json();
            if (tradeData.success) setTrades(tradeData.data || []);
          }
        } catch (err) {
          console.log('获取详细数据失败:', err);
        }
        
        // 尝试获取资产数据
        try {
          const assetResponse = await fetch('/api/trading/assets', {
            headers: {
              'Authorization': `Bearer ${localStorage.getItem('access_token')}`
            }
          });
          
          if (assetResponse.ok) {
            const assetResult = await assetResponse.json();
            if (assetResult.success) {
              // 合并资产数据
              data = { ...data, ...assetResult.data };
            }
          }
        } catch (assetErr) {
          console.log('获取资产数据失败:', assetErr);
        }
        
        // 获取历史资产数据用于净值曲线
        try {
          const historyResponse = await fetch('/api/trading/asset-history?days=30', {
            headers: {
              'Authorization': `Bearer ${localStorage.getItem('access_token')}`
            }
          });
          
          if (historyResponse.ok) {
            const historyResult = await historyResponse.json();
            if (historyResult.success) {
              setAssetHistory(historyResult.data || []);
            }
          }
        } catch (historyErr) {
          console.log('获取历史资产数据失败:', historyErr);
        }
        
        // 获取每日盈亏数据用于热力图
        try {
          const pnlResponse = await fetch('/api/trading/daily-pnl?days=90', {
            headers: {
              'Authorization': `Bearer ${localStorage.getItem('access_token')}`
            }
          });
          
          if (pnlResponse.ok) {
            const pnlResult = await pnlResponse.json();
            if (pnlResult.success) {
              setDailyPnlData(pnlResult.data || []);
            }
          }
        } catch (pnlErr) {
          console.log('获取每日盈亏数据失败:', pnlErr);
        }
        
        setDashboardData(data);
        setLastUpdateTime(new Date().toLocaleTimeString());
      } else {
        throw new Error('获取数据失败');
      }
      
    } catch (err: any) {
      setApiStatus('offline');
      const errorMessage = err.response?.data?.detail || err.message || '无法连接到API服务';
      setError(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDashboardData();
    
    // 设置定时刷新 - 每3分钟自动刷新一次
    const intervalId = setInterval(() => {
      if (apiStatus === 'online') {
        fetchDashboardData();
      }
    }, 180000);
    
    return () => clearInterval(intervalId);
  }, []); // 移除loading依赖，避免无限循环

  const handleLogout = async () => {
    setLogoutLoading(true);
    try {
      await logout();
    } catch (error) {
      console.error('Logout failed:', error);
    } finally {
      setLogoutLoading(false);
    }
  };

  const handleRefresh = () => {
    fetchDashboardData();
  };

  // 持仓表格列定义
  const positionColumns = [
    {
      title: '日期',
      dataIndex: 'checkTime',
      key: 'checkDate',
      width: 100,
      fixed: 'left' as const,
      render: (value: string) => value ? value.split(' ')[0] : ''
    },
    {
      title: '股票代码',
      dataIndex: 'stockCode',
      key: 'stockCode',
      width: 100
    },
    {
      title: '持仓数量',
      dataIndex: 'volume',
      key: 'volume',
      width: 80,
      render: (value: number) => value.toLocaleString()
    },
    {
      title: '可用数量', 
      dataIndex: 'availableVolume',
      key: 'availableVolume',
      width: 80,
      render: (value: number) => value.toLocaleString()
    },
    {
      title: '成本价',
      dataIndex: 'avgPrice',
      key: 'avgPrice', 
      width: 80,
      render: (value: number) => `¥${value.toFixed(2)}`
    },
    {
      title: '现价',
      dataIndex: 'currentPrice',
      key: 'currentPrice',
      width: 80,
      render: (value: number) => `¥${value.toFixed(2)}`
    },
    {
      title: '市值',
      dataIndex: 'marketValue',
      key: 'marketValue',
      width: 100,
      render: (value: number) => `¥${value.toLocaleString()}`
    },
    {
      title: '浮动盈亏',
      dataIndex: 'profitLoss',
      key: 'profitLoss',
      width: 100,
      render: (value: number) => (
        <span style={{ color: value >= 0 ? '#52c41a' : '#ff4d4f' }}>
          {value >= 0 ? '+' : ''}¥{value.toLocaleString()}
        </span>
      )
    },
    {
      title: '盈亏率',
      dataIndex: 'profitLossRatio',
      key: 'profitLossRatio',
      width: 80,
      render: (value: number) => (
        <span style={{ color: value >= 0 ? '#52c41a' : '#ff4d4f' }}>
          {value >= 0 ? '+' : ''}{(value * 100).toFixed(2)}%
        </span>
      )
    },
    {
      title: '更新时间',
      dataIndex: 'checkTime',
      key: 'checkTime',
      width: 120,
      render: (value: string) => value ? value.substring(0, 19) : ''
    }
  ];

  // 交易记录表格列定义
  const tradeColumns = [
    {
      title: '日期',
      dataIndex: 'trade_time',
      key: 'trade_date',
      width: 100,
      render: (value: string) => value ? value.split(' ')[0] : ''
    },
    {
      title: '时间',
      dataIndex: 'trade_time',
      key: 'trade_time',
      width: 80,
      render: (value: string) => value ? value.substring(11, 19) : ''
    },
    {
      title: '股票代码',
      dataIndex: 'stock_code', 
      key: 'stock_code',
      width: 100
    },
    {
      title: '方向',
      dataIndex: 'action',
      key: 'action',
      width: 60,
      render: (value: string) => (
        <span style={{ color: value === '买入' ? '#52c41a' : '#ff4d4f' }}>
          {value}
        </span>
      )
    },
    {
      title: '价格',
      dataIndex: 'price',
      key: 'price',
      width: 80,
      render: (value: number) => `¥${value.toFixed(2)}`
    },
    {
      title: '数量',
      dataIndex: 'volume',
      key: 'volume',
      width: 80,
      render: (value: number) => value.toLocaleString()
    },
    {
      title: '金额',
      dataIndex: 'amount',
      key: 'amount',
      width: 100,
      render: (value: number) => `¥${value.toLocaleString()}`
    },
    {
      title: '交易盈亏',
      dataIndex: 'profit_loss',
      key: 'profit_loss',
      width: 100,
      render: (value: number, record: any) => {
        // 如果数据中没有盈亏字段，可以基于买卖方向和当前价格估算
        // 这里先显示为0，实际应该从后端计算
        const profitLoss = value || 0;
        return (
          <span style={{ color: profitLoss >= 0 ? '#52c41a' : '#ff4d4f' }}>
            {profitLoss >= 0 ? '+' : ''}¥{profitLoss.toLocaleString()}
          </span>
        );
      }
    },
    {
      title: '盈亏比例',
      dataIndex: 'profit_ratio',
      key: 'profit_ratio',
      width: 80,
      render: (value: number, record: any) => {
        // 如果数据中没有盈亏比例字段，基于盈亏金额和交易金额计算
        const profitRatio = value || 0;
        return (
          <span style={{ color: profitRatio >= 0 ? '#52c41a' : '#ff4d4f' }}>
            {profitRatio >= 0 ? '+' : ''}{(profitRatio * 100).toFixed(2)}%
          </span>
        );
      }
    },
    {
      title: '策略',
      dataIndex: 'strategy_name',
      key: 'strategy_name',
      width: 100
    }
  ];


  // 盈亏柱状图数据
  const columnData = useMemo(() => {
    if (!positions || positions.length === 0) return [];
    return positions.map(item => ({
      stockCode: item.stockCode,
      profitLoss: item.profitLoss,
      type: item.profitLoss >= 0 ? '盈利' : '亏损'
    })).sort((a, b) => b.profitLoss - a.profitLoss);
  }, [positions]);

  // 计算交易盈亏的辅助函数
  const calculateTradeProfitLoss = (trade: any) => {
    // 获取该股票的持仓信息来计算盈亏
    const position = positions.find(pos => pos.stockCode === trade.stock_code);
    
    if (!position) {
      return { profitLoss: 0, profitRatio: 0 };
    }
    
    const currentPrice = position.currentPrice || 0;
    const avgCost = position.avgPrice || 0;
    const tradePrice = trade.price || 0;
    
    let profitLoss = 0;
    let profitRatio = 0;
    
    if (trade.action === '买入') {
      // 买入交易的盈亏：(当前价 - 买入价) × 数量
      profitLoss = (currentPrice - tradePrice) * trade.volume;
      profitRatio = currentPrice > 0 ? (currentPrice - tradePrice) / tradePrice : 0;
    } else if (trade.action === '卖出') {
      // 卖出交易的盈亏：(卖出价 - 成本价) × 数量  
      profitLoss = (tradePrice - avgCost) * trade.volume;
      profitRatio = avgCost > 0 ? (tradePrice - avgCost) / avgCost : 0;
    }
    
    return { profitLoss, profitRatio };
  };

  // 筛选后的交易数据（包含计算的盈亏信息）
  // eslint-disable-next-line react-hooks/exhaustive-deps
  const filteredTrades = useMemo(() => {
    if (!trades || trades.length === 0) return [];
    
    let processedTrades = trades.map(trade => {
      const { profitLoss, profitRatio } = calculateTradeProfitLoss(trade);
      return {
        ...trade,
        profit_loss: profitLoss,
        profit_ratio: profitRatio
      };
    });
    
    if (!dateFilter) return processedTrades;
    
    const [startDate, endDate] = dateFilter;
    return processedTrades.filter(trade => {
      if (!trade.trade_time) return false;
      const tradeDate = trade.trade_time.split(' ')[0]; // 获取日期部分
      return tradeDate >= startDate && tradeDate <= endDate;
    });
  }, [trades, dateFilter, calculateTradeProfitLoss]);

  // 净值曲线数据
  const lineData = useMemo(() => {
    if (!assetHistory || assetHistory.length === 0) return [];
    return assetHistory.map(item => ({
      date: item.date,
      value: item.total_asset,
      type: '总资产'
    }));
  }, [assetHistory]);

  // 日历热力图数据
  const heatmapData = useMemo(() => {
    if (!dailyPnlData || dailyPnlData.length === 0) return [];
    
    return dailyPnlData.map(item => ({
      date: item.date,
      count: Math.round(item.daily_return * 10000) / 100, // 转换为百分比，保留2位小数
      dailyPnl: item.daily_pnl,
      dailyReturn: item.daily_return,
      morningAsset: item.morning_asset,
      eveningAsset: item.evening_asset
    }));
  }, [dailyPnlData]);


  // 柱状图配置
  const columnConfig = {
    data: columnData.slice(0, 15), // 显示前15名
    xField: 'stockCode',
    yField: 'profitLoss',
    colorField: 'type',
    color: ['#52c41a', '#ff4d4f'],
    columnStyle: {
      radius: [2, 2, 0, 0]
    },
    tooltip: {
      formatter: (datum: any) => ({
        name: `股票: ${datum.stockCode}`,
        value: `盈亏: ¥${datum.profitLoss?.toLocaleString() || 0}`
      })
    },
    xAxis: {
      label: {
        autoRotate: true,
        autoHide: true,
        style: {
          fontSize: 10
        }
      }
    },
    yAxis: {
      label: {
        formatter: (v: string) => {
          const num = parseFloat(v);
          if (Math.abs(num) >= 10000) {
            return `${(num / 10000).toFixed(1)}万`;
          }
          return `${num.toLocaleString()}`;
        },
        style: {
          fontSize: 10
        }
      }
    },
    legend: {
      position: 'top' as const
    },
    height: 280
  };

  // 折线图配置
  const lineConfig = {
    data: lineData,
    xField: 'date',
    yField: 'value',
    colorField: 'type',
    color: ['#1890ff'],
    point: {
      size: 3,
      shape: 'circle',
      style: {
        fill: '#1890ff',
        stroke: '#fff',
        lineWidth: 1
      }
    },
    line: {
      style: {
        stroke: '#1890ff',
        lineWidth: 2
      }
    },
    tooltip: {
      formatter: (datum: any) => ({
        name: '总资产',
        value: `¥${datum.value?.toLocaleString() || 0}`
      })
    },
    xAxis: {
      label: {
        style: {
          fontSize: 10
        },
        formatter: (text: string) => {
          const date = new Date(text);
          return `${date.getMonth() + 1}/${date.getDate()}`;
        }
      }
    },
    yAxis: {
      label: {
        formatter: (v: string) => {
          const num = parseFloat(v);
          if (Math.abs(num) >= 10000) {
            return `${(num / 10000).toFixed(1)}万`;
          }
          return `${num.toLocaleString()}`;
        },
        style: {
          fontSize: 10
        }
      }
    },
    smooth: true,
    height: 280
  };

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Header style={{ 
        background: '#fff', 
        padding: '0 24px', 
        display: 'flex', 
        justifyContent: 'space-between', 
        alignItems: 'center',
        borderBottom: '1px solid #f0f0f0'
      }}>
        <div style={{ display: 'flex', alignItems: 'center' }}>
          <DashboardOutlined style={{ fontSize: '24px', color: '#1890ff', marginRight: '12px' }} />
          <Title level={3} style={{ margin: 0, color: '#1890ff' }}>
            QMT量化交易分析平台
          </Title>
        </div>
        
        <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
          <Tag color={apiStatus === 'online' ? 'green' : 'red'}>
            <span className={`status-indicator ${apiStatus === 'online' ? 'status-online' : 'status-offline'}`}></span>
            API {apiStatus === 'online' ? '在线' : '离线'}
          </Tag>
          
          {lastUpdateTime && (
            <span style={{ fontSize: '12px', color: '#666' }}>
              数据更新: {lastUpdateTime}
            </span>
          )}
          
          <Button 
            icon={<ReloadOutlined />} 
            onClick={handleRefresh}
            loading={loading}
          >
            刷新
          </Button>
          
          <span>欢迎, {user?.username}</span>
          
          <Button 
            type="primary" 
            icon={<LogoutOutlined />} 
            onClick={handleLogout}
            loading={logoutLoading}
          >
            登出
          </Button>
        </div>
      </Header>

      <Content className="dashboard-container">
        {error && (
          <Alert
            message="连接错误"
            description={error}
            type="error"
            showIcon
            style={{ marginBottom: 16 }}
            action={
              <Button size="small" onClick={handleRefresh}>
                重试
              </Button>
            }
          />
        )}

        {apiStatus === 'online' && (
          <>
            {/* 汇总数据区域 - 超紧凑布局 */}
            <div className="compact-summary">
              <Row gutter={[8, 4]}>
                <Col span={6}>
                  <Card className="dashboard-card" size="small">
                    <Statistic
                      title="总资产"
                      value={dashboardData.totalAssets || 0}
                      precision={2}
                      valueStyle={{ color: '#3f8600', fontSize: '14px' }}
                      prefix={<DollarOutlined />}
                      suffix="元"
                    />
                  </Card>
                </Col>
                
                <Col span={6}>
                  <Card className="dashboard-card" size="small">
                    <Statistic
                      title="可用资金"
                      value={dashboardData.availableCash || 0}
                      precision={2}
                      valueStyle={{ color: '#1890ff', fontSize: '14px' }}
                      prefix={<DollarOutlined />}
                      suffix="元"
                    />
                  </Card>
                </Col>
                
                <Col span={6}>
                  <Card className="dashboard-card" size="small">
                    <Statistic
                      title="持仓市值"
                      value={dashboardData.marketValue || 0}
                      precision={2}
                      valueStyle={{ color: '#722ed1', fontSize: '14px' }}
                      prefix={<TrophyOutlined />}
                      suffix="元"
                    />
                  </Card>
                </Col>
                
                <Col span={6}>
                  <Card className="dashboard-card" size="small">
                    <Statistic
                      title="今日交易金额"
                      value={dashboardData.todayTradeAmount || 0}
                      precision={0}
                      valueStyle={{ color: '#722ed1', fontSize: '14px' }}
                      prefix={<DollarOutlined />}
                      suffix="元"
                    />
                  </Card>
                </Col>
              </Row>
              
              <Row gutter={[8, 4]} style={{ marginTop: 4 }}>
                <Col span={6}>
                  <Card className="dashboard-card" size="small">
                    <Statistic
                      title="持仓数量"
                      value={dashboardData.positionCount || 0}
                      valueStyle={{ color: '#1890ff', fontSize: '14px' }}
                      suffix="只"
                    />
                  </Card>
                </Col>
                
                <Col span={6}>
                  <Card className="dashboard-card" size="small">
                    <Statistic
                      title={
                        <span>
                          资金占用率
                          <span style={{ fontSize: '10px', color: '#999', marginLeft: '4px' }}>
                            （盘后更新）
                          </span>
                        </span>
                      }
                      value={(dashboardData.fundUtilizationRate || 0) * 100}
                      precision={1}
                      valueStyle={{ color: '#722ed1', fontSize: '14px' }}
                      suffix="%"
                    />
                  </Card>
                </Col>
                
                <Col span={6}>
                  <Card className="dashboard-card" size="small">
                    <Statistic
                      title="今日买入金额"
                      value={dashboardData.todayBuyAmount || 0}
                      precision={0}
                      valueStyle={{ color: '#52c41a', fontSize: '14px' }}
                      prefix={<DollarOutlined />}
                      suffix="元"
                    />
                  </Card>
                </Col>
                
                <Col span={6}>
                  <Card className="dashboard-card" size="small">
                    <Statistic
                      title="今日卖出金额"
                      value={dashboardData.todaySellAmount || 0}
                      precision={0}
                      valueStyle={{ color: '#ff4d4f', fontSize: '14px' }}
                      prefix={<DollarOutlined />}
                      suffix="元"
                    />
                  </Card>
                </Col>
              </Row>
            </div>
          </>
        )}

        {apiStatus === 'offline' && !loading && (
          <Card>
            <div style={{ textAlign: 'center', padding: '40px' }}>
              <Title level={4}>API服务离线</Title>
              <p>无法连接到后端API服务，请确保后端服务正在运行。</p>
              <p>后端API地址: <code>http://localhost:8000</code></p>
              <Button type="primary" onClick={handleRefresh} loading={loading}>
                重试连接
              </Button>
            </div>
          </Card>
        )}

            {/* 净值曲线区域 */}
            <Row gutter={[16, 16]} style={{ marginBottom: '16px' }}>
              <Col span={24}>
                <Card 
                  title="总资产净值曲线" 
                  className="dashboard-card" 
                  style={{ height: '320px' }}
                  bodyStyle={{ padding: '12px' }}
                >
                  <div style={{ height: '260px' }}>
                    {lineData.length > 0 ? (
                      <Line {...lineConfig} />
                    ) : (
                      <div style={{ textAlign: 'center', color: '#999', paddingTop: '100px' }}>
                        <div style={{ fontSize: '16px', marginBottom: '8px' }}>📈 净值曲线</div>
                        <div style={{ fontSize: '14px', marginBottom: '4px' }}>
                          {loading ? '数据加载中...' : '暂无历史数据'}
                        </div>
                        <div style={{ fontSize: '12px', color: '#ccc' }}>
                          需要积累多日数据后才能显示净值变化趋势
                        </div>
                      </div>
                    )}
                  </div>
                </Card>
              </Col>
            </Row>

            {/* 详细数据区域 - 数据可视化和表格 */}
            <Row gutter={[16, 16]}>
              <Col span={12}>
                <Card 
                  title="每日盈亏热力图" 
                  className="dashboard-card" 
                  style={{ height: '420px' }}
                  bodyStyle={{ padding: '12px' }}
                >
                  <div style={{ height: '360px' }}>
                    {heatmapData.length > 0 ? (
                      <div className="heatmap-container">
                        <CalendarHeatmap
                          startDate={new Date(Date.now() - 90 * 24 * 60 * 60 * 1000)}
                          endDate={new Date()}
                          values={heatmapData}
                          classForValue={(value: any) => {
                            if (!value || value.count === 0) return 'color-empty';
                            if (value.count < -2) return 'color-red-4';
                            if (value.count < -1) return 'color-red-3';
                            if (value.count < -0.5) return 'color-red-2';
                            if (value.count < 0) return 'color-red-1';
                            if (value.count <= 0.5) return 'color-green-1';
                            if (value.count <= 1) return 'color-green-2';
                            if (value.count <= 2) return 'color-green-3';
                            return 'color-green-4';
                          }}
                          tooltipDataAttrs={(value: any) => {
                            if (!value || !value.date) return {};
                            return {
                              'data-tip': value.count ? `${value.date}: ${value.count.toFixed(2)}%` : `${value.date}: 无数据`
                            };
                          }}
                          onClick={(value: any) => {
                            if (value) {
                              console.log('点击日期:', value.date, '收益率:', value.count + '%');
                            }
                          }}
                        />
                        <div style={{ 
                          marginTop: '16px', 
                          display: 'flex', 
                          justifyContent: 'center', 
                          alignItems: 'center', 
                          fontSize: '12px',
                          color: '#666'
                        }}>
                          <span style={{ marginRight: '8px' }}>少</span>
                          <div style={{ 
                            display: 'flex', 
                            gap: '2px',
                            marginRight: '8px'
                          }}>
                            <div className="color-empty" style={{ width: '10px', height: '10px', border: '1px solid #d0d7de' }}></div>
                            <div className="color-red-1" style={{ width: '10px', height: '10px', backgroundColor: '#ffebe9' }}></div>
                            <div className="color-red-2" style={{ width: '10px', height: '10px', backgroundColor: '#ffc1bc' }}></div>
                            <div className="color-red-3" style={{ width: '10px', height: '10px', backgroundColor: '#ff7b72' }}></div>
                            <div className="color-red-4" style={{ width: '10px', height: '10px', backgroundColor: '#f85149' }}></div>
                            <div className="color-green-1" style={{ width: '10px', height: '10px', backgroundColor: '#d1f7d1' }}></div>
                            <div className="color-green-2" style={{ width: '10px', height: '10px', backgroundColor: '#acf2bd' }}></div>
                            <div className="color-green-3" style={{ width: '10px', height: '10px', backgroundColor: '#6fdc8c' }}></div>
                            <div className="color-green-4" style={{ width: '10px', height: '10px', backgroundColor: '#00a36c' }}></div>
                          </div>
                          <span>多</span>
                        </div>
                      </div>
                    ) : (
                      <div style={{ textAlign: 'center', color: '#999', paddingTop: '150px' }}>
                        <div style={{ fontSize: '16px', marginBottom: '8px' }}>📅 每日盈亏热力图</div>
                        <div style={{ fontSize: '14px', marginBottom: '4px' }}>
                          {loading ? '数据加载中...' : '暂无盈亏数据'}
                        </div>
                        <div style={{ fontSize: '12px', color: '#ccc' }}>
                          需要完整的开盘前和收盘后数据才能显示盈亏热力图
                        </div>
                      </div>
                    )}
                  </div>
                </Card>
              </Col>
              
              <Col span={12}>
                <Card 
                  title="持仓盈亏分析 (TOP15)" 
                  className="dashboard-card" 
                  style={{ height: '420px' }}
                  bodyStyle={{ padding: '12px' }}
                >
                  <div style={{ height: '360px' }}>
                    {columnData.length > 0 ? (
                      <Column {...columnConfig} />
                    ) : (
                      <div style={{ textAlign: 'center', color: '#999', paddingTop: '150px' }}>
                        数据加载中...
                      </div>
                    )}
                  </div>
                </Card>
              </Col>
            </Row>

            {/* 详细表格数据区域 */}
            <Row gutter={[16, 16]}>
              <Col span={24}>
                <Card 
                  title={
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      <span>详细数据</span>
                      <Space>
                        <DatePicker.RangePicker
                          size="small"
                          placeholder={['开始日期', '结束日期']}
                          onChange={(dates, dateStrings) => {
                            if (dates && dates[0] && dates[1]) {
                              setDateFilter([dateStrings[0], dateStrings[1]]);
                            } else {
                              setDateFilter(null);
                            }
                          }}
                          style={{ width: 240 }}
                        />
                      </Space>
                    </div>
                  }
                  className="dashboard-card" 
                  style={{ height: '420px' }}
                  bodyStyle={{ padding: '8px' }}
                >
                  <Tabs 
                    size="small" 
                    items={[
                      {
                        key: 'positions',
                        label: `持仓明细 (${positions.length}只)`,
                        children: (
                          <Table
                            columns={positionColumns}
                            dataSource={positions.map((item, index) => ({ ...item, key: index }))}
                            pagination={{
                              size: 'small',
                              showSizeChanger: true,
                              showQuickJumper: true,
                              showTotal: (total, range) => `第 ${range[0]}-${range[1]} 条/共 ${total} 条`,
                              pageSize: 10,
                              pageSizeOptions: ['10', '20', '50'],
                              position: ['bottomCenter']
                            }}
                            scroll={{ y: 220, x: 1200 }}
                            size="small"
                            loading={loading && positions.length === 0}
                          />
                        )
                      },
                      {
                        key: 'trades',
                        label: `交易记录 (${filteredTrades.length}${dateFilter ? '/筛选' : ''})`,
                        children: (
                          <Table
                            columns={tradeColumns}
                            dataSource={filteredTrades.map((item, index) => ({ ...item, key: index }))}
                            pagination={{
                              size: 'small',
                              showSizeChanger: true,
                              showQuickJumper: true,
                              showTotal: (total, range) => `第 ${range[0]}-${range[1]} 条/共 ${total} 条`,
                              pageSize: 15,
                              pageSizeOptions: ['15', '30', '50'],
                              position: ['bottomCenter']
                            }}
                            scroll={{ y: 220, x: 1260 }}
                            size="small"
                            loading={loading && trades.length === 0}
                          />
                        )
                      }
                    ]}
                  />
                </Card>
              </Col>
            </Row>
      </Content>
    </Layout>
  );
};

export default Dashboard;