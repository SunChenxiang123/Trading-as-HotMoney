import logging
import time
from agents.trading_agent import TradingAgent
from services.market_monitor import MarketMonitor
from config import load_config

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    """主程序入口"""
    logger.info("启动A股交易辅助Agent")
    
    # 加载配置
    config = load_config()
    
    # 初始化核心组件
    trading_agent = TradingAgent()
    market_monitor = MarketMonitor(trading_agent)
    
    try:
        # 启动市场监控
        market_monitor.start_monitoring()
        
        # 交互式用户输入
        while True:
            user_input = input("\n请输入股票代码或查询内容（输入'exit'退出，'clear'清空对话）: ")
            user_input = user_input.strip()
            
            if user_input.lower() == 'exit':
                logger.info("退出程序")
                break
            elif user_input.lower() == 'clear':
                trading_agent.clear_conversation()
                print("已清空对话历史")
                continue
            
            # 处理用户输入
            if user_input:
                result = trading_agent.process_user_input(user_input)
                if result:
                    print("\n分析结果：")
                    print(result)
        
    except KeyboardInterrupt:
        logger.info("用户中断程序")
    finally:
        market_monitor.stop_monitoring()
        logger.info("程序已关闭")

if __name__ == "__main__":
    main()
    