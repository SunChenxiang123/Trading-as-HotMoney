const mongoose = require('mongoose')
const dotenv = require('dotenv')
const { StockBasic, StockDaily, IndexDaily, ChatHistory } = require('../models/stockModel')

dotenv.config()

class DBService {
  constructor() {
    this.mongoUri = process.env.MONGO_URI
    this.isConnected = false
  }

  // 连接数据库
  async connect() {
    if (this.isConnected) {
      return
    }

    try {
      await mongoose.connect(this.mongoUri, {
        useNewUrlParser: true,
        useUnifiedTopology: true
      })
      this.isConnected = true
      console.log('MongoDB连接成功')
    } catch (error) {
      console.error('MongoDB连接失败:', error)
      // 在开发环境下，如果数据库连接失败，不影响应用运行
    }
  }

  // 断开数据库连接
  async disconnect() {
    if (this.isConnected) {
      await mongoose.disconnect()
      this.isConnected = false
      console.log('MongoDB连接断开')
    }
  }

  // 保存股票基本信息
  async saveStockBasic(data) {
    try {
      await this.connect()
      
      // 批量保存，存在则更新
      for (const item of data) {
        await StockBasic.findOneAndUpdate(
          { ts_code: item.ts_code },
          item,
          { upsert: true, new: true }
        )
      }
      
      console.log('股票基本信息保存成功')
      return true
    } catch (error) {
      console.error('保存股票基本信息失败:', error)
      return false
    }
  }

  // 保存股票日线数据
  async saveStockDaily(data) {
    try {
      await this.connect()
      
      // 批量保存，存在则更新
      for (const item of data) {
        await StockDaily.findOneAndUpdate(
          { ts_code: item.ts_code, trade_date: item.trade_date },
          item,
          { upsert: true, new: true }
        )
      }
      
      console.log('股票日线数据保存成功')
      return true
    } catch (error) {
      console.error('保存股票日线数据失败:', error)
      return false
    }
  }

  // 保存指数日线数据
  async saveIndexDaily(data) {
    try {
      await this.connect()
      
      // 批量保存，存在则更新
      for (const item of data) {
        await IndexDaily.findOneAndUpdate(
          { ts_code: item.ts_code, trade_date: item.trade_date },
          item,
          { upsert: true, new: true }
        )
      }
      
      console.log('指数日线数据保存成功')
      return true
    } catch (error) {
      console.error('保存指数日线数据失败:', error)
      return false
    }
  }

  // 查询股票基本信息
  async getStockBasic(query = {}) {
    try {
      await this.connect()
      return await StockBasic.find(query).lean()
    } catch (error) {
      console.error('查询股票基本信息失败:', error)
      return []
    }
  }

  // 查询股票日线数据
  async getStockDaily(tsCode, startDate, endDate) {
    try {
      await this.connect()
      return await StockDaily.find({
        ts_code: tsCode,
        trade_date: { $gte: startDate, $lte: endDate }
      })
      .sort({ trade_date: 1 })
      .lean()
    } catch (error) {
      console.error('查询股票日线数据失败:', error)
      return []
    }
  }

  // 查询指数日线数据
  async getIndexDaily(tsCode, startDate, endDate) {
    try {
      await this.connect()
      return await IndexDaily.find({
        ts_code: tsCode,
        trade_date: { $gte: startDate, $lte: endDate }
      })
      .sort({ trade_date: 1 })
      .lean()
    } catch (error) {
      console.error('查询指数日线数据失败:', error)
      return []
    }
  }

  // 保存聊天记录
  async saveChatHistory(userInput, botResponse) {
    try {
      await this.connect()
      const chat = new ChatHistory({
        user_input: userInput,
        bot_response: botResponse
      })
      await chat.save()
      return true
    } catch (error) {
      console.error('保存聊天记录失败:', error)
      return false
    }
  }

  // 查询聊天记录
  async getChatHistory(limit = 50) {
    try {
      await this.connect()
      return await ChatHistory.find()
        .sort({ created_at: -1 })
        .limit(limit)
        .lean()
    } catch (error) {
      console.error('查询聊天记录失败:', error)
      return []
    }
  }
}

module.exports = new DBService()