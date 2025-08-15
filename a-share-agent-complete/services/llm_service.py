import requests
import json
import time
import logging
from typing import Dict, List, Optional, Tuple
from config.api_config import DEEPSEEK_CONFIG
from config.user_preferences import USER_PREFERENCES
from utils.cache import Cache  # 引入缓存工具

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LLMService:
    """大语言模型服务，负责与Deepseek API交互，提供市场分析和投资建议"""
    
    def __init__(self):
        self.api_key = DEEPSEEK_CONFIG["api_key"]
        self.api_url = DEEPSEEK_CONFIG["api_url"]
        self.timeout = DEEPSEEK_CONFIG["timeout"]
        self.model = DEEPSEEK_CONFIG["model"]
        
        # 初始化系统提示词
        self.system_prompt = self._build_system_prompt()
        
        # 对话历史管理（支持多轮对话）
        self.conversation_history: List[Dict] = []
        
        # 缓存机制（减少重复请求）
        self.cache = Cache(ttl=300)  # 缓存5分钟
        
        # 默认模型参数
        self.default_params = {
            "temperature": 0.7,
            "max_tokens": 1000,
            "top_p": 0.9,
            "frequency_penalty": 0.0,
            "presence_penalty": 0.0
        }
        
        # 检查API配置
        self._validate_config()

    def _validate_config(self) -> None:
        """验证API配置的完整性"""
        required_fields = ["api_key", "api_url", "model"]
        for field in required_fields:
            if not DEEPSEEK_CONFIG.get(field):
                logger.warning(f"Deepseek配置不完整，缺少{field}")

    def _build_system_prompt(self) -> str:
        """构建系统提示词，包含用户投资偏好和Agent角色定义"""
        prompt = """你是一个专业的A股交易辅助顾问，需要根据提供的市场数据为用户提供投资建议。
        
用户的投资偏好如下：
- 风险承受能力：{risk_tolerance}
- 投资期限：{investment_horizon}
- 关注行业：{focus_sectors}
- 投资风格：{investment_style}
- 资金规模：{capital_size}
- 禁止投资：{restrictions}

请遵循以下规则提供建议：
1. 基于提供的市场数据和统计信息进行分析
2. 分析应包括市场情绪和潜在投资机会
3. 建议必须符合用户的投资偏好和交易模式
4. 提供具体、可操作的建议，避免模糊表述
5. 明确说明分析依据和潜在风险
6. 当需要更详细的数据支持分析时，可以调用工具获取
7. 回答需结构清晰，使用Markdown格式分点说明

工具调用格式（仅在需要时使用）：{{"action": "tool_name", "parameters": {{"param1": "value1", ...}}}}
可用工具：
- get_stock_data(stock_code): 获取指定股票的详细数据
- get_sector_data(sector_name): 获取指定行业板块数据
- get_index_data(index_code): 获取指定指数数据
- get_market_news(keyword): 获取市场相关新闻
"""
        
        return prompt.format(
            risk_tolerance=USER_PREFERENCES.get("risk_tolerance", "中等"),
            investment_horizon=USER_PREFERENCES.get("investment_horizon", "中期"),
            focus_sectors=USER_PREFERENCES.get("focus_sectors", "未指定"),
            investment_style=USER_PREFERENCES.get("investment_style", "价值投资"),
            capital_size=USER_PREFERENCES.get("capital_size", "未指定"),
            restrictions=USER_PREFERENCES.get("restrictions", "无")
        )

    def _create_payload(self, user_message: str, **kwargs) -> Dict:
        """创建API请求 payload，支持动态参数覆盖"""
        # 合并默认参数和自定义参数
        params = {** self.default_params, **kwargs}
        
        # 构建消息列表（系统提示 + 历史对话 + 新消息）
        messages = [{"role": "system", "content": self.system_prompt}]
        messages.extend(self.conversation_history)
        messages.append({"role": "user", "content": user_message})
        
        return {
            "model": self.model,
            "messages": messages,** params
        }

    def _call_api(self, payload: Dict) -> Optional[Dict]:
        """调用Deepseek API并返回原始响应"""
        try:
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}"
            }
            
            logger.info(f"调用LLM API: {self.model}")
            response = requests.post(
                self.api_url,
                headers=headers,
                json=payload,
                timeout=self.timeout
            )
            
            response.raise_for_status()  # 触发HTTP错误
            return response.json()
            
        except requests.exceptions.HTTPError as e:
            logger.error(f"API请求失败: {str(e)}")
            logger.error(f"响应内容: {response.text if 'response' in locals() else '无'}")
        except requests.exceptions.Timeout:
            logger.error(f"API请求超时（{self.timeout}秒）")
        except Exception as e:
            logger.error(f"API调用发生意外错误: {str(e)}")
        
        return None

    def get_market_analysis(self, market_data: Dict, **kwargs) -> Optional[Tuple[str, bool]]:
        """
        获取市场分析
        :param market_data: 市场数据
        :param kwargs: 模型参数（如temperature, max_tokens等）
        :return: 分析结果和是否需要工具调用的标志
        """
        # 生成缓存键
        cache_key = f"market_analysis:{hash(json.dumps(market_data, sort_keys=True))}"
        
        # 尝试从缓存获取
        cached_result = self.cache.get(cache_key)
        if cached_result:
            logger.info("从缓存获取市场分析结果")
            return cached_result, False
        
        try:
            user_message = f"请分析以下市场数据并提供投资建议：\n{json.dumps(market_data, ensure_ascii=False, indent=2)}"
            
            payload = self._create_payload(user_message,** kwargs)
            response = self._call_api(payload)
            
            if response and "choices" in response and len(response["choices"]) > 0:
                result = response["choices"][0]["message"]["content"]
                
                # 更新对话历史
                self.conversation_history.append({"role": "user", "content": user_message})
                self.conversation_history.append({"role": "assistant", "content": result})
                
                # 限制历史长度，避免请求过大
                if len(self.conversation_history) > 10:
                    self.conversation_history = self.conversation_history[-10:]
                
                # 检查是否需要工具调用
                need_tool = self._check_tool_call(result)
                
                # 存入缓存（如果不需要工具调用）
                if not need_tool:
                    self.cache.set(cache_key, result)
                
                return result, need_tool
            
            logger.warning("未从API获取到有效市场分析结果")
            return None, False
            
        except Exception as e:
            logger.error(f"获取市场分析时发生错误: {e}")
            return None, False

    def get_stock_analysis(self, stock_code: str, stock_data: Dict, market_context: Dict, **kwargs) -> Optional[Tuple[str, bool]]:
        """
        获取个股分析
        :param stock_code: 股票代码
        :param stock_data: 个股数据
        :param market_context: 市场背景数据
        :param kwargs: 模型参数
        :return: 分析结果和是否需要工具调用的标志
        """
        # 生成缓存键
        cache_key = f"stock_analysis:{stock_code}:{hash(json.dumps(stock_data, sort_keys=True))}"
        
        # 尝试从缓存获取
        cached_result = self.cache.get(cache_key)
        if cached_result:
            logger.info(f"从缓存获取股票{stock_code}的分析结果")
            return cached_result, False
        
        try:
            user_message = (
                f"请分析以下股票并提供投资建议，结合当前市场环境：\n"
                f"股票代码：{stock_code}\n"
                f"股票数据：\n{json.dumps(stock_data, ensure_ascii=False, indent=2)}\n"
                f"市场背景：\n{json.dumps(market_context, ensure_ascii=False, indent=2)}"
            )
            
            payload = self._create_payload(user_message,** kwargs)
            response = self._call_api(payload)
            
            if response and "choices" in response and len(response["choices"]) > 0:
                result = response["choices"][0]["message"]["content"]
                
                # 更新对话历史
                self.conversation_history.append({"role": "user", "content": user_message})
                self.conversation_history.append({"role": "assistant", "content": result})
                
                # 限制历史长度
                if len(self.conversation_history) > 10:
                    self.conversation_history = self.conversation_history[-10:]
                
                # 检查是否需要工具调用
                need_tool = self._check_tool_call(result)
                
                # 存入缓存（如果不需要工具调用）
                if not need_tool:
                    self.cache.set(cache_key, result)
                
                return result, need_tool
            
            logger.warning(f"未从API获取到股票{stock_code}的有效分析结果")
            return None, False
            
        except Exception as e:
            logger.error(f"获取股票{stock_code}分析时发生错误: {e}")
            return None, False

    def _check_tool_call(self, response: str) -> bool:
        """检查模型响应是否包含工具调用请求"""
        if "```json" in response and "```" in response:
            try:
                json_str = response.split("```json")[1].split("```")[0].strip()
                tool_call = json.loads(json_str)
                if "action" in tool_call and "parameters" in tool_call:
                    logger.info(f"检测到工具调用: {tool_call['action']}")
                    return True
            except json.JSONDecodeError:
                logger.warning("工具调用格式错误，无法解析JSON")
            except Exception as e:
                logger.warning(f"检查工具调用时发生错误: {e}")
        return False

    def process_user_query(self, query: str, context_data: Dict = None, **kwargs) -> Optional[Tuple[str, bool]]:
        """
        处理用户的自然语言查询
        :param query: 用户查询内容
        :param context_data: 相关的上下文数据
        :param kwargs: 模型参数
        :return: 回答结果和是否需要工具调用的标志
        """
        try:
            # 构建包含上下文的用户消息
            if context_data:
                user_message = (
                    f"用户查询: {query}\n"
                    f"相关市场数据: \n{json.dumps(context_data, ensure_ascii=False, indent=2)}"
                )
            else:
                user_message = query
            
            payload = self._create_payload(user_message,** kwargs)
            response = self._call_api(payload)
            
            if response and "choices" in response and len(response["choices"]) > 0:
                result = response["choices"][0]["message"]["content"]
                
                # 更新对话历史
                self.conversation_history.append({"role": "user", "content": user_message})
                self.conversation_history.append({"role": "assistant", "content": result})
                
                # 限制历史长度
                if len(self.conversation_history) > 10:
                    self.conversation_history = self.conversation_history[-10:]
                
                # 检查是否需要工具调用
                need_tool = self._check_tool_call(result)
                return result, need_tool
            
            logger.warning("未从API获取到有效查询结果")
            return None, False
            
        except Exception as e:
            logger.error(f"处理用户查询时发生错误: {e}")
            return None, False

    def clear_conversation(self) -> None:
        """清除对话历史"""
        self.conversation_history = []
        logger.info("已清除对话历史")

    def get_tool_call_details(self, response: str) -> Optional[Dict]:
        """解析响应中的工具调用详情"""
        if "```json" in response and "```" in response:
            try:
                json_str = response.split("```json")[1].split("```")[0].strip()
                return json.loads(json_str)
            except json.JSONDecodeError:
                logger.warning("工具调用格式错误，无法解析JSON")
            except Exception as e:
                logger.warning(f"解析工具调用时发生错误: {e}")
        return None
    