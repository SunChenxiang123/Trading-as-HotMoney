# API配置文件

# 东方财富网API配置
EASTMONEY_CONFIG = {
    "timeout": 10,          # 请求超时时间(秒)
    "retry_count": 3,       # 请求重试次数
    "request_interval": 2   # 请求间隔时间(秒)，避免频繁请求被限制
}

# Deepseek API配置
DEEPSEEK_CONFIG = {
    "api_key": "",          # 请填写你的Deepseek API密钥
    "api_url": "https://api.deepseek.com/v1/chat/completions",  # Deepseek API地址
    "timeout": 30,          # 超时时间(秒)
    "model": "deepseek-chat" # 使用的模型名称
}

# 其他金融API配置可以在此处添加
# FINANCIAL_API_CONFIG = {
#     ...
# }
    