# A股行情分析Agent应用

基于大模型的A股行情分析Agent应用，包含数据获取、可视化面板和Chatbot功能。

## 功能特性

### 1. 行情数据获取与存储
- 支持获取A股股票基本信息
- 支持获取股票日线数据
- 支持获取指数日线数据
- 数据自动保存到MongoDB数据库

### 2. 可视化面板
- 多种图表类型：折线图、面积图、成交量图
- 支持股票选择和日期范围筛选
- 实时显示关键统计数据
- 多指标对比分析

### 3. Chatbot对话
- 与大模型进行自然语言对话
- 支持投资咨询和行情分析
- 聊天记录自动保存
- 响应式设计，界面友好

## 技术栈

### 后端
- Node.js + Express
- MongoDB + Mongoose
- Axios（API请求）
- OpenAI API（大模型交互）

### 前端
- React 18
- Ant Design（UI组件）
- Recharts（图表库）
- Vite（构建工具）

## 项目结构

```
stock-agent-app/
├── client/                 # 前端React应用
│   ├── src/
│   │   ├── components/     # React组件
│   │   │   ├── StockChart.jsx   # 股票图表组件
│   │   │   └── ChatBot.jsx       # 聊天机器人组件
│   │   ├── App.jsx         # 主应用组件
│   │   ├── main.jsx        # 应用入口
│   │   └── index.css       # 全局样式
│   ├── index.html          # HTML入口
│   ├── vite.config.js      # Vite配置
│   └── package.json        # 前端依赖
├── services/               # 后端服务
│   ├── stockService.js     # 股票数据服务
│   ├── dbService.js        # 数据库服务
│   └── aiService.js        # AI服务
├── models/                 # 数据库模型
│   └── stockModel.js       # 股票数据模型
├── server.js               # 后端服务器
├── .env                    # 环境配置
├── package.json            # 后端依赖
└── README.md               # 项目说明
```

## 安装与运行

### 1. 环境要求
- Node.js 16+
- MongoDB 4.4+（可选，用于数据存储）

### 2. 安装依赖

```bash
# 安装所有依赖
npm run install:all
```

### 3. 配置环境变量

复制 `.env` 文件并配置相应的API密钥和数据库连接信息：

```bash
# 示例配置
PORT=5000
OPENAI_API_KEY=your_openai_api_key
MONGO_URI=mongodb://localhost:27017/stock_agent
STOCK_API_BASE_URL=http://api.tushare.pro
TUSHARE_TOKEN=your_tushare_token
```

### 4. 启动应用

```bash
# 同时启动前端和后端
npm run dev

# 或分别启动
npm run server      # 启动后端服务
npm run client      # 启动前端开发服务器
```

### 5. 访问应用

- 前端应用：http://localhost:3000
- 后端API：http://localhost:5000

## API接口

### 股票数据接口
- `GET /api/stocks/basic` - 获取股票基本信息
- `GET /api/stocks/daily` - 获取股票日线数据
- `GET /api/index/daily` - 获取指数日线数据
- `POST /api/stocks/save` - 保存股票数据到数据库

### 聊天接口
- `POST /api/chat/completion` - AI聊天接口
- `GET /api/chat/history` - 获取聊天历史

### AI分析接口
- `POST /api/ai/analyze` - AI分析股票数据
- `POST /api/ai/advice` - 生成投资建议

### 健康检查
- `GET /api/health` - 服务健康检查

## 使用说明

### 1. 行情可视化
- 在左侧菜单选择"行情可视化"
- 从下拉菜单选择股票
- 设置日期范围
- 选择图表类型（折线图、面积图、成交量图）
- 查看关键统计数据和图表

### 2. AI助手
- 在左侧菜单选择"AI助手"
- 在输入框中输入您的问题或指令
- 点击"发送"按钮或按Enter键发送消息
- 查看AI的回复
- 可以继续提问进行多轮对话

## 开发说明

### 添加新的股票数据源

1. 在 `services/stockService.js` 中添加新的API调用方法
2. 在 `server.js` 中添加相应的API路由
3. 在前端组件中调用新的API获取数据

### 自定义大模型提示词

在 `services/aiService.js` 中修改系统提示词，调整大模型的行为：

```javascript
{
  role: 'system',
  content: '你是一个专业的A股行情分析助手，能够提供准确的股市信息和投资建议。'
}
```

### 添加新的图表类型

在 `client/src/components/StockChart.jsx` 中的 `renderChart` 函数中添加新的图表类型：

```javascript
case 'new-chart-type':
  return (
    <ResponsiveContainer width="100%" height={400}>
      {/* 新的图表组件 */}
    </ResponsiveContainer>
  );
```

## 注意事项

1. 本项目使用了模拟数据，实际部署时需要配置真实的API密钥
2. 大模型API调用可能产生费用，请合理使用
3. 建议在生产环境中添加身份验证和权限控制
4. 定期备份MongoDB数据库，防止数据丢失

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request，共同完善这个项目。


