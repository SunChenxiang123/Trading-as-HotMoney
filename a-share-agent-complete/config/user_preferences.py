"""用户投资偏好配置"""

USER_PREFERENCES = {
    # 风险承受能力：低、中、高
    "risk_tolerance": "中等",
    
    # 投资期限：短期（<3个月）、中期（3-12个月）、长期（>12个月）
    "investment_horizon": "中期",
    
    # 关注行业：可指定多个行业
    "focus_sectors": ["新能源", "半导体", "医疗健康"],
    
    # 投资风格：价值投资、成长投资、趋势投资、量化投资等
    "investment_style": "价值投资",
    
    # 资金规模：小、中、大
    "capital_size": "中等",
    
    # 禁止投资：如特定行业、ST股等
    "restrictions": ["ST股票", "高负债房地产企业"],
    
    # 交易频率偏好：低频、中频、高频
    "trading_frequency": "低频",
    
    # 最大持仓数量
    "max_positions": 10,
    
    # 单只股票最大仓位比例（%）
    "max_position_ratio": 15
}
    