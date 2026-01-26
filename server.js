const express = require('express')
const cors = require('cors')
const dotenv = require('dotenv')
const stockService = require('./services/stockService')
const dbService = require('./services/dbService')
const aiService = require('./services/aiService')

dotenv.config()

const app = express()
const PORT = process.env.PORT || 5000

// 中间件
app.use(cors())
app.use(express.json())

// API路由

// 获取股票基本信息
app.get('/api/stocks/basic', async (req, res) => {
  try {
    const data = await stockService.getStockBasic()
    res.json(data)
  } catch (error) {
    res.status(500).json({ error: '获取股票基本信息失败' })
  }
})

// 获取股票日线数据
app.get('/api/stocks/daily', async (req, res) => {
  const { ts_code, start_date, end_date } = req.query
  try {
    const data = await stockService.getDailyData(ts_code, start_date, end_date)
    const processedData = stockService.calculateIndicators(data.data.items)
    res.json(processedData)
  } catch (error) {
    res.status(500).json({ error: '获取股票日线数据失败' })
  }
})

// 获取指数日线数据
app.get('/api/index/daily', async (req, res) => {
  const { ts_code, start_date, end_date } = req.query
  try {
    const data = await stockService.getIndexDailyData(ts_code, start_date, end_date)
    const processedData = stockService.calculateIndicators(data.data.items)
    res.json(processedData)
  } catch (error) {
    res.status(500).json({ error: '获取指数日线数据失败' })
  }
})

// 保存股票数据到数据库
app.post('/api/stocks/save', async (req, res) => {
  const { type, data } = req.body
  try {
    let result
    if (type === 'basic') {
      result = await dbService.saveStockBasic(data)
    } else if (type === 'daily') {
      result = await dbService.saveStockDaily(data)
    }
    res.json({ success: result })
  } catch (error) {
    res.status(500).json({ error: '保存股票数据失败' })
  }
})

// AI聊天接口
app.post('/api/chat/completion', async (req, res) => {
  const { message, history } = req.body
  try {
    const response = await aiService.chatCompletion(message, history)
    
    // 保存聊天记录到数据库
    await dbService.saveChatHistory(message, response)
    
    res.json({ content: response })
  } catch (error) {
    res.status(500).json({ error: 'AI对话失败' })
  }
})

// 获取聊天历史
app.get('/api/chat/history', async (req, res) => {
  const { limit } = req.query
  try {
    const history = await dbService.getChatHistory(parseInt(limit) || 50)
    res.json(history)
  } catch (error) {
    res.status(500).json({ error: '获取聊天历史失败' })
  }
})

// AI分析股票数据
app.post('/api/ai/analyze', async (req, res) => {
  const { stockData, query } = req.body
  try {
    const analysis = await aiService.analyzeStockData(stockData, query)
    res.json({ analysis })
  } catch (error) {
    res.status(500).json({ error: '股票数据分析失败' })
  }
})

// 生成投资建议
app.post('/api/ai/advice', async (req, res) => {
  const { stockInfo } = req.body
  try {
    const advice = await aiService.generateInvestmentAdvice(stockInfo)
    res.json({ advice })
  } catch (error) {
    res.status(500).json({ error: '生成投资建议失败' })
  }
})

// 健康检查接口
app.get('/api/health', (req, res) => {
  res.json({ status: 'ok', message: '服务运行正常' })
})

// 启动服务器
app.listen(PORT, () => {
  console.log(`服务器运行在 http://localhost:${PORT}`)
  console.log('API接口列表:')
  console.log('GET  /api/stocks/basic      - 获取股票基本信息')
  console.log('GET  /api/stocks/daily      - 获取股票日线数据')
  console.log('GET  /api/index/daily       - 获取指数日线数据')
  console.log('POST /api/stocks/save       - 保存股票数据到数据库')
  console.log('POST /api/chat/completion   - AI聊天接口')
  console.log('GET  /api/chat/history      - 获取聊天历史')
  console.log('POST /api/ai/analyze        - AI分析股票数据')
  console.log('POST /api/ai/advice         - 生成投资建议')
  console.log('GET  /api/health            - 健康检查接口')
})