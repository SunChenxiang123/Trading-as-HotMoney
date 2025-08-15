import time
import threading
import logging
from typing import Optional
from config.market_rules import MARKET_TRIGGER_RULES
from data.data_manager import DataManager

logger = logging.getLogger(__name__)

class MarketMonitor:
    """市场监控服务，定期检查市场状态并触发分析"""
    
    def __init__(self, trading_agent):
        self.trading_agent = trading_agent
        self.data_manager = DataManager()
        self.running = False
        self.monitor_thread = None
        self.last_analysis_time = 0
        self.last_market_state = None
        
    def start_monitoring(self) -> None:
        """启动市场监控线程"""
        self.running = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
        logger.info("市场监控已启动")
    
    def stop_monitoring(self) -> None:
        """停止市场监控"""
        self.running = False
        if self.monitor_thread:
            self.monitor_thread.join()
        logger.info("市场监控已停止")
    
    def _monitor_loop(self) -> None:
        """监控循环，定期检查市场状态"""
        while self.running:
            try:
                # 检查是否需要触发分析
                self._check_triggers()
            except Exception as e:
                logger.error(f"市场监控出错: {e}")
            
            # 休眠指定时间（例如30秒）
            time.sleep(MARKET_TRIGGER_RULES.get("check_interval", 30))
    
    def _check_triggers(self) -> None:
        """检查是否满足触发分析的条件"""
        current_time = time.time()
        market_state = self.data_manager.get_market_state()
        
        # 检查时间间隔触发条件
        time_since_last = current_time - self.last_analysis_time
        if time_since_last >= MARKET_TRIGGER_RULES.get("time_interval", 300):  # 默认5分钟
            self._trigger_analysis(f"达到时间间隔({time_since_last:.0f}秒)")
            self.last_analysis_time = current_time
        
        # 检查市场变化触发条件
        if self.last_market_state and market_state:
            if self._is_significant_change(self.last_market_state, market_state):
                self._trigger_analysis("检测到市场显著变化")
        
        # 更新市场状态
        self.last_market_state = market_state
    
    def _is_significant_change(self, previous: dict, current: dict) -> bool:
        """判断市场是否发生显著变化"""
        # 检查主要指数涨跌幅是否超过阈值
        main_indices = MARKET_TRIGGER_RULES.get("main_indices", ["000001", "399001"])
        change_threshold = MARKET_TRIGGER_RULES.get("change_threshold", 1.0)  # 1%
        
        for index_code in main_indices:
            prev_index = previous.get("indices", {}).get(index_code)
            curr_index = current.get("indices", {}).get(index_code)
            
            if prev_index and curr_index:
                try:
                    prev_close = prev_index.get("昨收价", 0)
                    curr_price = curr_index.get("最新价", 0)
                    
                    if prev_close > 0:
                        change = abs((curr_price - prev_close) / prev_close * 100)
                        if change >= change_threshold:
                            return True
                except Exception as e:
                    logger.warning(f"计算指数变化时出错: {e}")
        
        # 检查涨跌家数变化
        if "market_breadth" in previous and "market_breadth" in current:
            prev_up = previous["market_breadth"].get("上涨家数", 0)
            prev_down = previous["market_breadth"].get("下跌家数", 0)
            curr_up = current["market_breadth"].get("上涨家数", 0)
            curr_down = current["market_breadth"].get("下跌家数", 0)
            
            # 市场情绪反转检查
            if (prev_up > prev_down and curr_up < curr_down) or \
               (prev_up < prev_down and curr_up > curr_down):
                return True
        
        return False
    
    def _trigger_analysis(self, reason: str) -> None:
        """触发市场分析"""
        logger.info(f"触发市场分析: {reason}")
        try:
            # 获取分析结果
            analysis = self.trading_agent.get_market_analysis()
            
            # 输出分析结果（实际应用中可发送通知等）
            if analysis:
                print(f"\n===== 市场分析更新 ({reason}) =====")
                print(analysis)
                print("==================================\n")
                
        except Exception as e:
            logger.error(f"触发市场分析时出错: {e}")
    