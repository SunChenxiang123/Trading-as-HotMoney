# A股交易辅助Agent

这是一个基于Python的A股交易辅助Agent，利用金融API获取市场数据，并结合Deepseek大模型提供投资分析和建议。

## 功能特点

- 实时监测股票市场状态
- 根据预设规则或时间间隔触发大模型分析
- 结合市场数据和用户投资偏好提供个性化分析
- 支持股票代码查询，实时返回分析结果

## 安装说明

1. 克隆项目代码库
2. 安装依赖：`pip install -r requirements.txt`
3. 配置API密钥和用户偏好（在config目录下）
   - 修改`config/api_config.py`，填入你的Deepseek API密钥
   - 根据个人情况修改`config/user_preferences.py`中的投资偏好设置
4. 运行主程序：`python main.py`

## 配置说明

- `config/api_config.py`：配置金融API和Deepseek API的密钥
- `config/market_rules.py`：设置触发分析的市场规则
- `config/user_preferences.py`：配置用户的投资偏好和交易模式

## 使用说明

运行程序后，进入交互式模式，可以：

- 输入股票代码获取该股票的分析
- 输入自然语言查询（如"今天市场怎么样？"、"推荐几个新能源行业的股票"）
- 输入"exit"退出程序
- 输入"clear"清空对话历史

市场监控会在后台自动运行，当检测到市场发生重大变化或达到分析时间间隔时，会自动进行分析并展示结果。

## 项目结构

- `main.py`：程序入口
- `agents/`：Agent核心逻辑
- `services/`：各类服务实现（LLM服务、市场监控）
- `data/`：数据获取与管理
- `config/`：配置文件
- `utils/`：工具函数
