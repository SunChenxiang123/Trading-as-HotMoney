import logging
from typing import Optional, Dict, Any
from services.llm_service import LLMService
from data.data_manager import DataManager
from config.user_preferences import USER_PREFERENCES

logger = logging.getLogger(__name__)

class TradingAgent:
    """交易辅助Agent，协调数据获取和LLM分析"""
    
    def __init__(self):
        """初始化Agent组件"""
        self.llm_service = LLMService()
        self.data_manager = DataManager()
        self.market_context = None
        
    def refresh_market_context(self) -> None:
        """刷新市场上下文数据"""
        try:
            self.market_context = self.data_manager.get_market_overview()
            logger.info("市场上下文数据已更新")
        except Exception as e:
            logger.error(f"刷新市场上下文失败: {e}")
    
    def get_stock_analysis(self, stock_code: str) -> Optional[str]:
        """
        获取个股分析
        :param stock_code: 股票代码
        :return: 分析结果
        """
        try:
            # 确保有最新的市场上下文
            if not self.market_context:
                self.refresh_market_context()
                
            # 获取个股数据
            stock_data = self.data_manager.get_stock_data(stock_code)
            if not stock_data:
                return f"无法获取股票{stock_code}的数据"
            
            # 获取LLM分析
            analysis, need_tool = self.llm_service.get_stock_analysis(
                stock_code=stock_code,
                stock_data=stock_data,
                market_context=self.market_context or {}
            )
            
            # 处理工具调用需求
            if need_tool and analysis:
                tool_details = self.llm_service.get_tool_call_details(analysis)
                if tool_details:
                    return self._process_tool_call(tool_details)
            
            return analysis
            
        except Exception as e:
            logger.error(f"获取个股分析失败: {e}")
            return f"分析股票{stock_code}时发生错误: {str(e)}"
    
    def get_market_analysis(self) -> Optional[str]:
        """获取市场整体分析"""
        try:
            # 获取市场数据
            market_data = self.data_manager.get_market_overview()
            if not market_data:
                return "无法获取市场数据"
            
            # 获取LLM分析
            analysis, need_tool = self.llm_service.get_market_analysis(market_data)
            
            # 处理工具调用需求
            if need_tool and analysis:
                tool_details = self.llm_service.get_tool_call_details(analysis)
                if tool_details:
                    return self._process_tool_call(tool_details)
            
            return analysis
            
        except Exception as e:
            logger.error(f"获取市场分析失败: {e}")
            return f"分析市场时发生错误: {str(e)}"
    
    def process_user_input(self, user_input: str) -> Optional[str]:
        """
        处理用户输入
        :param user_input: 用户输入内容
        :return: 响应结果
        """
        # 检查是否为股票代码（简单判断：6位数字）
        if user_input.isdigit() and len(user_input) == 6:
            return self.get_stock_analysis(user_input)
        
        # 否则视为普通查询
        try:
            # 准备上下文数据
            context_data = self.data_manager.get_relevant_data(user_input)
            
            # 调用LLM处理查询
            response, need_tool = self.llm_service.process_user_query(
                query=user_input,
                context_data=context_data
            )
            
            # 处理工具调用
            if need_tool and response:
                tool_details = self.llm_service.get_tool_call_details(response)
                if tool_details:
                    return self._process_tool_call(tool_details)
            
            return response
            
        except Exception as e:
            logger.error(f"处理用户输入失败: {e}")
            return f"处理查询时发生错误: {str(e)}"
    
    def _process_tool_call(self, tool_details: Dict[str, Any]) -> Optional[str]:
        """
        处理工具调用请求
        :param tool_details: 工具调用详情
        :return: 处理结果
        """
        tool_name = tool_details.get("action")
        parameters = tool_details.get("parameters", {})
        
        logger.info(f"处理工具调用: {tool_name} {parameters}")
        
        # 根据工具名称调用相应的数据获取方法
        try:
            if tool_name == "get_stock_data":
                stock_code = parameters.get("stock_code")
                if stock_code:
                    data = self.data_manager.get_stock_data(stock_code)
                    return self.llm_service.process_user_query(
                        query=f"基于以下补充数据继续分析: {data}",
                        context_data=data
                    )[0]
            
            elif tool_name == "get_sector_data":
                sector_name = parameters.get("sector_name")
                if sector_name:
                    data = self.data_manager.get_sector_data(sector_name)
                    return self.llm_service.process_user_query(
                        query=f"基于以下行业数据继续分析: {data}",
                        context_data=data
                    )[0]
            
            elif tool_name == "get_index_data":
                index_code = parameters.get("index_code")
                if index_code:
                    data = self.data_manager.get_index_data(index_code)
                    return self.llm_service.process_user_query(
                        query=f"基于以下指数数据继续分析: {data}",
                        context_data=data
                    )[0]
            
            elif tool_name == "get_market_news":
                keyword = parameters.get("keyword")
                if keyword:
                    data = self.data_manager.get_market_news(keyword)
                    return self.llm_service.process_user_query(
                        query=f"基于以下新闻继续分析: {data}",
                        context_data=data
                    )[0]
            
            else:
                return f"不支持的工具调用: {tool_name}"
                
        except Exception as e:
            logger.error(f"处理工具调用时发生错误: {e}")
            return f"获取补充数据时发生错误: {str(e)}"
        
        return None
    
    def clear_conversation(self) -> None:
        """清空对话历史"""
        self.llm_service.clear_conversation()
    