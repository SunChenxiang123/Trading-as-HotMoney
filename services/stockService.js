const axios = require('axios')
const dotenv = require('dotenv')

dotenv.config()

class StockService {
  constructor() {
    this.apiBaseUrl = process.env.STOCK_API_BASE_URL
    this.token = process.env.TUSHARE_TOKEN
  }

  // 获取股票基本信息
  async getStockBasic() {
    try {
      // 实际项目中替换为真实API调用
      // const response = await axios.post(this.apiBaseUrl, {
      //   api_name: 'stock_basic',
      //   token: this.token,
      //   params: {
      //     list_status: 'L'
      //   },
      //   fields: 'ts_code,symbol,name,area,industry,list_date'
      // })
      
      // 返回模拟数据
      return this.mockStockBasicData()
    } catch (error) {
      console.error('获取股票基本信息失败:', error)
      return this.mockStockBasicData() // 失败时返回模拟数据
    }
  }

  // 获取股票日线数据
  async getDailyData(tsCode, startDate, endDate) {
    try {
      // 实际项目中替换为真实API调用
      // const response = await axios.post(this.apiBaseUrl, {
      //   api_name: 'daily',
      //   token: this.token,
      //   params: {
      //     ts_code: tsCode,
      //     start_date: startDate,
      //     end_date: endDate
      //   },
      //   fields: 'ts_code,trade_date,open,high,low,close,vol'
      // })
      
      // 返回模拟数据
      return this.mockDailyData(tsCode, startDate, endDate)
    } catch (error) {
      console.error('获取股票日线数据失败:', error)
      return this.mockDailyData(tsCode, startDate, endDate) // 失败时返回模拟数据
    }
  }

  // 获取指数日线数据
  async getIndexDailyData(tsCode, startDate, endDate) {
    try {
      // 实际项目中替换为真实API调用
      // const response = await axios.post(this.apiBaseUrl, {
      //   api_name: 'index_daily',
      //   token: this.token,
      //   params: {
      //     ts_code: tsCode,
      //     start_date: startDate,
      //     end_date: endDate
      //   },
      //   fields: 'ts_code,trade_date,open,high,low,close,vol'
      // })
      
      // 返回模拟数据
      return this.mockIndexDailyData(tsCode, startDate, endDate)
    } catch (error) {
      console.error('获取指数日线数据失败:', error)
      return this.mockIndexDailyData(tsCode, startDate, endDate) // 失败时返回模拟数据
    }
  }

  // 计算股票指标
  calculateIndicators(data) {
    // 简单的指标计算示例
    const result = data.map((item, index) => {
      // 计算涨跌幅
      const prevClose = index > 0 ? data[index - 1].close : item.close
      const change = item.close - prevClose
      const pctChange = (change / prevClose) * 100
      
      return {
        ...item,
        change: change.toFixed(2),
        pctChange: pctChange.toFixed(2)
      }
    })
    
    return result
  }

  // 模拟股票基本数据
  mockStockBasicData() {
    return {
      code: 0,
      msg: '',
      data: {
        fields: ['ts_code', 'symbol', 'name', 'area', 'industry', 'list_date'],
        items: [
          ['000001.SZ', '000001', '平安银行', '深圳', '银行', '19910403'],
          ['600000.SH', '600000', '浦发银行', '上海', '银行', '19991110'],
          ['600036.SH', '600036', '招商银行', '上海', '银行', '20020409'],
          ['000858.SZ', '000858', '五粮液', '四川', '酿酒', '19980427'],
          ['600519.SH', '600519', '贵州茅台', '贵州', '酿酒', '20010827']
        ]
      }
    }
  }

  // 模拟股票日线数据
  mockDailyData(tsCode, startDate, endDate) {
    const dates = this.generateDates(startDate, endDate)
    const data = dates.map(date => {
      const open = Math.random() * 100 + 100
      const high = open + Math.random() * 10
      const low = open - Math.random() * 10
      const close = low + Math.random() * (high - low)
      const vol = Math.random() * 1000000 + 500000
      
      return {
        ts_code: tsCode,
        trade_date: date,
        open: parseFloat(open.toFixed(2)),
        high: parseFloat(high.toFixed(2)),
        low: parseFloat(low.toFixed(2)),
        close: parseFloat(close.toFixed(2)),
        vol: parseInt(vol)
      }
    })
    
    return {
      code: 0,
      msg: '',
      data: {
        items: data
      }
    }
  }

  // 模拟指数日线数据
  mockIndexDailyData(tsCode, startDate, endDate) {
    const dates = this.generateDates(startDate, endDate)
    const data = dates.map(date => {
      const open = Math.random() * 500 + 3000
      const high = open + Math.random() * 50
      const low = open - Math.random() * 50
      const close = low + Math.random() * (high - low)
      const vol = Math.random() * 1000000000 + 500000000
      
      return {
        ts_code: tsCode,
        trade_date: date,
        open: parseFloat(open.toFixed(2)),
        high: parseFloat(high.toFixed(2)),
        low: parseFloat(low.toFixed(2)),
        close: parseFloat(close.toFixed(2)),
        vol: parseInt(vol)
      }
    })
    
    return {
      code: 0,
      msg: '',
      data: {
        items: data
      }
    }
  }

  // 生成日期范围
  generateDates(startDate, endDate) {
    const dates = []
    const start = new Date(startDate)
    const end = new Date(endDate)
    
    for (let d = new Date(start); d <= end; d.setDate(d.getDate() + 1)) {
      const dateString = d.toISOString().split('T')[0].replace(/-/g, '')
      dates.push(dateString)
    }
    
    return dates
  }
}

module.exports = new StockService()