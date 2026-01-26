import React, { useState, useEffect, useRef } from 'react'
import { Input, Button, Card, Avatar } from 'antd'
import axios from 'axios'

const { TextArea } = Input

function ChatBot() {
  const [messages, setMessages] = useState([])
  const [inputValue, setInputValue] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const messagesEndRef = useRef(null)

  // 初始化加载聊天历史
  useEffect(() => {
    const fetchChatHistory = async () => {
      try {
        // 实际项目中从API获取
        // const response = await axios.get('/api/chat/history')
        // setMessages(response.data.reverse())
        
        // 使用模拟数据
        setMessages([
          {
            id: 1,
            role: 'bot',
            content: '您好！我是您的A股行情分析助手，有什么可以帮助您的吗？',
            timestamp: new Date().toISOString()
          }
        ])
      } catch (error) {
        console.error('获取聊天历史失败:', error)
      }
    }

    fetchChatHistory()
  }, [])

  // 自动滚动到底部
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  // 发送消息
  const handleSend = async () => {
    if (!inputValue.trim() || isLoading) return

    const userMessage = {
      id: Date.now(),
      role: 'user',
      content: inputValue.trim(),
      timestamp: new Date().toISOString()
    }

    setMessages(prev => [...prev, userMessage])
    setInputValue('')
    setIsLoading(true)

    try {
      // 实际项目中调用API
      // const response = await axios.post('/api/chat/completion', {
      //   message: inputValue.trim()
      // })
      // 
      // const botMessage = {
      //   id: Date.now() + 1,
      //   role: 'bot',
      //   content: response.data.content,
      //   timestamp: new Date().toISOString()
      // }
      
      // 模拟AI响应
      setTimeout(() => {
        const botMessage = {
          id: Date.now() + 1,
          role: 'bot',
          content: generateMockResponse(inputValue.trim()),
          timestamp: new Date().toISOString()
        }
        setMessages(prev => [...prev, botMessage])
        setIsLoading(false)
      }, 1000)
    } catch (error) {
      console.error('发送消息失败:', error)
      setIsLoading(false)
    }
  }

  // 生成模拟响应
  const generateMockResponse = (userInput) => {
    const responses = [
      '根据最新的行情数据，贵州茅台（600519.SH）今日收盘价为1750.00元，较昨日上涨2.5%。',
      '从技术面来看，上证指数目前处于3500点附近震荡，短期支撑位在3450点。',
      '最近银行板块表现强劲，主要受益于货币政策宽松预期。',
      '建议关注新能源和半导体板块的投资机会，长期增长潜力较大。',
      '今日成交量较昨日有所放大，市场活跃度提升。',
      '从估值角度来看，目前A股整体市盈率处于合理区间。',
      '近期外资持续流入，显示对A股市场的信心增强。',
      '建议投资者保持合理仓位，关注业绩确定性高的优质个股。'
    ]
    
    return responses[Math.floor(Math.random() * responses.length)]
  }

  // 处理键盘事件
  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  return (
    <Card title="AI行情助手" className="chat-container" style={{ height: '100%' }}>
      <div className="chat-messages" style={{ height: 'calc(100% - 120px)', overflowY: 'auto' }}>
        {messages.map(message => (
          <div key={message.id} className={`message ${message.role}`}>
            <div style={{ display: 'flex', alignItems: 'flex-start', gap: '10px' }}>
              <Avatar
                icon={message.role === 'user' ? '👤' : '🤖'}
                style={{ marginTop: '5px' }}
              />
              <div>
                <div>{message.content}</div>
                <div style={{ fontSize: '12px', color: '#999', marginTop: '5px' }}>
                  {new Date(message.timestamp).toLocaleTimeString()}
                </div>
              </div>
            </div>
          </div>
        ))}
        <div ref={messagesEndRef} />
      </div>
      <div className="chat-input">
        <TextArea
          placeholder="请输入您的问题..."
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          onPressEnter={handleKeyPress}
          rows={4}
          style={{ marginBottom: '10px' }}
        />
        <Button
          type="primary"
          onClick={handleSend}
          loading={isLoading}
          style={{ width: '100%' }}
        >
          {isLoading ? '正在思考...' : '发送'}
        </Button>
      </div>
    </Card>
  )
}

export default ChatBot