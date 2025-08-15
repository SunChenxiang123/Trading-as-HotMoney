import logging
from typing import Dict, List, Optional, Any
from data.eastmoney_api import EastMoneyAPI
# 可以在这里添加其他数据源的API

logger = logging.getLogger(__name__)

class DataManager:
    """数据管理器，统一管理各类市场数据的获取"""
    
    def __init__(self):
        """初始化数据源"""
        self.eastmoney_api = EastMoneyAPI()
        # 可以添加其他数据源
        # self.other_api = OtherDataSourceAPI()
        
        # 缓存最近获取的数据
        self.recent_data = {
            "market_overview": None,
            "stock_data": {},
            "sector_data": {},
            "index_data": {},
            "news": {}
        }
    
    def get_stock_data(self, stock_code: str) -> Optional[Dict]:
        """
        获取个股数据
        :param stock_code: 股票代码
        :return: 个股数据字典
        """
        try:
            # 先检查缓存
            if stock_code in self.recent_data["stock_data"]:
                return self.recent_data["stock_data"][stock_code]
            
            # 从数据源获取
            stock_data = self.eastmoney_api.get_stock_quote(stock_code)
            if not stock_data:
                logger.warning(f"无法获取股票{stock_code}数据")
                return None
            
            # 获取资金流向补充数据
            capital_flow = self.eastmoney_api.get_capital_flow(stock_code)
            if capital_flow:
                stock_data.update(capital_flow)
            
            # 更新缓存
            self.recent_data["stock_data"][stock_code] = stock_data
            return stock_data
            
        except Exception as e:
            logger.error(f"获取股票{stock_code}数据失败: {e}")
            return None
    
    def get_index_data(self, index_code: str) -> Optional[Dict]:
        """
        获取指数数据
        :param index_code: 指数代码
        :return: 指数数据字典
        """
        try:
            if index_code in self.recent_data["index_data"]:
                return self.recent_data["index_data"][index_code]
            
            index_data = self.eastmoney_api.get_index_quote(index_code)
            if index_data:
                self.recent_data["index_data"][index_code] = index_data
            return index_data
            
        except Exception as e:
            logger.error(f"获取指数{index_code}数据失败: {e}")
            return None
    
    def get_sector_data(self, sector_name: str = None) -> Optional[List[Dict]]:
        """
        获取行业板块数据
        :param sector_name: 板块名称（可选）
        :return: 板块数据列表
        """
        try:
            sectors = self.eastmoney_api.get_sector_market()
            if not sectors:
                return None
                
            # 如果指定了板块名称，过滤结果
            if sector_name:
                sectors = [s for s in sectors if sector_name in s.get("板块名称", "")]
            
            # 更新缓存
            self.recent_data["sector_data"] = {s["板块名称"]: s for s in sectors}
            return sectors
            
        except Exception as e:
            logger.error(f"获取行业板块数据失败: {e}")
            return None
    
    def get_market_news(self, keyword: str) -> Optional[List[Dict]]:
        """
        获取市场新闻
        :param keyword: 关键词
        :return: 新闻列表
        """
        try:
            if keyword in self.recent_data["news"]:
                return self.recent_data["news"][keyword]
            
            # 先尝试按股票代码获取新闻
            if keyword.isdigit():
                news = self.eastmoney_api.get_stock_news(keyword)
            else:
                # 否则按关键词获取（这里可以扩展其他新闻源）
                news = None  # 可以实现通用新闻搜索
            
            if news:
                self.recent_data["news"][keyword] = news
            return news
            
        except Exception as e:
            logger.error(f"获取{keyword}相关新闻失败: {e}")
            return None
    
    def get_market_overview(self) -> Optional[Dict]:
        """获取市场整体概况"""
        try:
            overview = self.eastmoney_api.get_market_overview()
            if overview:
                self.recent_data["market_overview"] = overview
            return overview
        except Exception as e:
            logger.error(f"获取市场概况失败: {e}")
            return None
    
    def get_market_state(self) -> Optional[Dict]:
        """获取市场状态快照，用于检测市场变化"""
        try:
            overview = self.get_market_overview()
            if not overview:
                return None
                
            # 提取关键状态信息
            indices = {}
            for name, data in overview.get("主要指数", {}).items():
                code = data.get("指数代码")
                if code:
                    indices[code] = {
                        "最新价": data.get("最新价"),
                        "涨跌幅(%)": data.get("涨跌幅(%)"),
                        "昨收价": data.get("昨收价")
                    }
            
            return {
                "indices": indices,
                "market_breadth": overview.get("市场统计", {}),
                "timestamp": overview.get("更新时间")
            }
            
        except Exception as e:
            logger.error(f"获取市场状态失败: {e}")
            return None
    
    def get_relevant_data(self, query: str) -> Optional[Dict]:
        """
        根据查询内容获取相关数据
        :param query: 用户查询
        :return: 相关数据集合
        """
        # 简单实现：获取市场概览作为通用上下文
        # 更复杂的实现可以分析查询关键词，获取相关行业/股票数据
        return {
            "market_overview": self.get_market_overview(),
            "hot_stocks": self.eastmoney_api.get_hot_stocks(count=5)
        }
    