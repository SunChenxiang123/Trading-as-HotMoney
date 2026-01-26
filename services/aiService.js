const OpenAI = require('openai')
const dotenv = require('dotenv')

dotenv.config()

class AIService {
  constructor() {
    this.openai = new OpenAI({
      apiKey: process.env.OPENAI_API_KEY
    })
    this.model = process.env.OPENAI_MODEL || 'gpt-3.5-turbo'
  }

  // 与大模型对话
  async chatCompletion(prompt, history = []) {
    try {
      // 实际项目中调用真实的OpenAI API
      // const response = await this.openai.chat.completions.create({
      //   model: this.model,
      //   messages: [
      //     {
      //       role: 'system',
      //       content: '你是一个专业的A股行情分析助手，能够提供准确的股市信息和投资建议。'
      //     },
      //     ...history,
      //     {
      //       role: 'user',
      //       content: prompt
      //     }
      //   ],
      //   temperature: 0.7,
      //   max_tokens: 1000
      // })
      
      // return response.choices[0].message.content
      
      // 返回模拟响应
      return this.generateMockResponse(prompt)
    } catch (error) {
      console.error('大模型对话失败:', error)
      // 失败时返回模拟响应
      return this.generateMockResponse(prompt)
    }
  }

  // 生成模拟响应
  generateMockResponse(prompt) {
    const responses = [
      '根据最新的行情数据，贵州茅台（600519.SH）今日收盘价为1750.00元，较昨日上涨2.5%。',
      '从技术面来看，上证指数目前处于3500点附近震荡，短期支撑位在3450点。',
      '最近银行板块表现强劲，主要受益于货币政策宽松预期。',
      '建议关注新能源和半导体板块的投资机会，长期增长潜力较大。',
      '今日成交量较昨日有所放大，市场活跃度提升。',
      '从估值角度来看，目前A股整体市盈率处于合理区间。',
      '近期外资持续流入，显示对A股市场的信心增强。',
      '建议投资者保持合理仓位，关注业绩确定性高的优质个股。',
      '根据基本面分析，该公司最近三个季度的营收和净利润均保持两位数增长。',
      '技术指标显示，该股目前处于多头排列，有进一步上涨的可能。'
    ]
    
    return responses[Math.floor(Math.random() * responses.length)]
  }

  // 分析股票数据
  async analyzeStockData(stockData, query) {
    try {
      // 实际项目中调用真实的OpenAI API进行数据分析
      // const response = await this.openai.chat.completions.create({
      //   model: this.model,
      //   messages: [
      //     {
      //       role: 'system',
      //       content: '你是一个专业的股票数据分析专家，能够根据提供的股票数据回答用户的问题。'
      //     },
      //     {
      //       role: 'user',
      //       content: `请根据以下股票数据回答问题：\n${JSON.stringify(stockData)}\n问题：${query}`
      //     }
      //   ],
      //   temperature: 0.7,
      //   max_tokens: 1000
      // })
      
      // return response.choices[0].message.content
      
      // 返回模拟分析结果
      return `根据数据分析，${query}的结果显示该股票近期表现${Math.random() > 0.5 ? '良好' : '一般'}，建议${Math.random() > 0.5 ? '持有' : '观望'}。`
    } catch (error) {
      console.error('股票数据分析失败:', error)
      return '数据分析失败，请稍后重试。'
    }
  }

  // 生成投资建议
  async generateInvestmentAdvice(stockInfo) {
    try {
      // 实际项目中调用真实的OpenAI API生成投资建议
      // const response = await this.openai.chat.completions.create({
      //   model: this.model,
      //   messages: [
      //     {
      //       role: 'system',
      //       content: '你是一个专业的投资顾问，能够根据股票信息生成合理的投资建议。'
      //     },
      //     {
      //       role: 'user',
      //       content: `请根据以下股票信息生成投资建议：\n${JSON.stringify(stockInfo)}`
      //     }
      //   ],
      //   temperature: 0.7,
      //   max_tokens: 1000
      // })
      
      // return response.choices[0].message.content
      
      // 返回模拟投资建议
      return `基于${stockInfo.name}的基本面和技术面分析，建议${Math.random() > 0.5 ? '逢低买入' : '谨慎观望'}，目标价位${Math.round(Math.random() * 100 + 100)}元，止损价位${Math.round(Math.random() * 50 + 50)}元。`
    } catch (error) {
      console.error('生成投资建议失败:', error)
      return '生成投资建议失败，请稍后重试。'
    }
  }
}

module.exports = new AIService()