const mongoose = require('mongoose')

// 股票基本信息模型
const stockBasicSchema = new mongoose.Schema({
  ts_code: {
    type: String,
    required: true,
    unique: true
  },
  symbol: {
    type: String,
    required: true
  },
  name: {
    type: String,
    required: true
  },
  area: {
    type: String
  },
  industry: {
    type: String
  },
  list_date: {
    type: String
  },
  created_at: {
    type: Date,
    default: Date.now
  }
})

// 股票日线数据模型
const stockDailySchema = new mongoose.Schema({
  ts_code: {
    type: String,
    required: true
  },
  trade_date: {
    type: String,
    required: true
  },
  open: {
    type: Number,
    required: true
  },
  high: {
    type: Number,
    required: true
  },
  low: {
    type: Number,
    required: true
  },
  close: {
    type: Number,
    required: true
  },
  vol: {
    type: Number,
    required: true
  },
  change: {
    type: Number
  },
  pctChange: {
    type: Number
  },
  created_at: {
    type: Date,
    default: Date.now
  }
}, {
  index: [
    { fields: { ts_code: 1, trade_date: 1 }, unique: true }
  ]
})

// 指数日线数据模型
const indexDailySchema = new mongoose.Schema({
  ts_code: {
    type: String,
    required: true
  },
  trade_date: {
    type: String,
    required: true
  },
  open: {
    type: Number,
    required: true
  },
  high: {
    type: Number,
    required: true
  },
  low: {
    type: Number,
    required: true
  },
  close: {
    type: Number,
    required: true
  },
  vol: {
    type: Number,
    required: true
  },
  change: {
    type: Number
  },
  pctChange: {
    type: Number
  },
  created_at: {
    type: Date,
    default: Date.now
  }
}, {
  index: [
    { fields: { ts_code: 1, trade_date: 1 }, unique: true }
  ]
})

// 聊天记录模型
const chatHistorySchema = new mongoose.Schema({
  user_input: {
    type: String,
    required: true
  },
  bot_response: {
    type: String,
    required: true
  },
  created_at: {
    type: Date,
    default: Date.now
  }
})

// 导出模型
const StockBasic = mongoose.model('StockBasic', stockBasicSchema)
const StockDaily = mongoose.model('StockDaily', stockDailySchema)
const IndexDaily = mongoose.model('IndexDaily', indexDailySchema)
const ChatHistory = mongoose.model('ChatHistory', chatHistorySchema)

module.exports = {
  StockBasic,
  StockDaily,
  IndexDaily,
  ChatHistory
}