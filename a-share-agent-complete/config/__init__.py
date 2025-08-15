"""配置模块，加载和管理所有配置"""

from config.api_config import EASTMONEY_CONFIG, DEEPSEEK_CONFIG
from config.market_rules import MARKET_TRIGGER_RULES
from config.user_preferences import USER_PREFERENCES

def load_config() -> dict:
    """加载所有配置并返回配置字典"""
    return {
        "eastmoney": EASTMONEY_CONFIG,
        "deepseek": DEEPSEEK_CONFIG,
        "market_rules": MARKET_TRIGGER_RULES,
        "user_preferences": USER_PREFERENCES
    }
    