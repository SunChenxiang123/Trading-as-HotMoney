import React, { useState, useEffect } from 'react'
import { LineChart, Line, AreaChart, Area, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'
import { Select, DatePicker, Card, Row, Col, Statistic } from 'antd'
import axios from 'axios'

const { Option } = Select
const { RangePicker } = DatePicker

function StockChart() {
  const [stockData, setStockData] = useState([])
  const [selectedStock, setSelectedStock] = useState('600519.SH')
  const [dateRange, setDateRange] = useState([null, null])
  const [stockList, setStockList] = useState([])
  const [chartType, setChartType] = useState('line')

  // 初始化股票列表
  useEffect(() => {
    const fetchStockList = async () => {
      try {
        // 实际项目中从API获取
        // const response = await axios.get('/api/stocks/basic')
        // setStockList(response.data)
        
        // 使用模拟数据
        setStockList([
          { ts_code: '000001.SZ', name: '平安银行' },
          { ts_code: '600000.SH', name: '浦发银行' },
          { ts_code: '600036.SH', name: '招商银行' },
          { ts_code: '000858.SZ', name: '五粮液' },
          { ts_code: '600519.SH', name: '贵州茅台' }
        ])
      } catch (error) {
        console.error('获取股票列表失败:', error)
      }
    }

    fetchStockList()
  }, [])

  // 获取股票数据
  useEffect(() => {
    const fetchStockData = async () => {
      try {
        // 格式化日期
        const startDate = dateRange[0] ? dateRange[0].format('YYYYMMDD') : '20240101'
        const endDate = dateRange[1] ? dateRange[1].format('YYYYMMDD') : '20241231'
        
        // 实际项目中从API获取
        // const response = await axios.get(`/api/stocks/daily?ts_code=${selectedStock}&start_date=${startDate}&end_date=${endDate}`)
        // setStockData(response.data)
        
        // 使用模拟数据
        const mockData = generateMockData(selectedStock, startDate, endDate)
        setStockData(mockData)
      } catch (error) {
        console.error('获取股票数据失败:', error)
      }
    }

    fetchStockData()
  }, [selectedStock, dateRange])

  // 生成模拟数据
  const generateMockData = (tsCode, startDate, endDate) => {
    const start = new Date(startDate.replace(/(\d{4})(\d{2})(\d{2})/, '$1-$2-$3'))
    const end = new Date(endDate.replace(/(\d{4})(\d{2})(\d{2})/, '$1-$2-$3'))
    const data = []
    
    let basePrice = 100
    if (tsCode === '600519.SH') {
      basePrice = 1700 // 贵州茅台
    } else if (tsCode === '000858.SZ') {
      basePrice = 140 // 五粮液
    }
    
    for (let d = new Date(start); d <= end; d.setDate(d.getDate() + 1)) {
      if (d.getDay() === 0 || d.getDay() === 6) continue // 跳过周末
      
      const randomChange = (Math.random() - 0.5) * 10
      const close = basePrice + randomChange
      const open = close + (Math.random() - 0.5) * 5
      const high = Math.max(open, close) + Math.random() * 3
      const low = Math.min(open, close) - Math.random() * 3
      const vol = Math.random() * 10000000 + 5000000
      
      basePrice = close
      
      data.push({
        date: d.toISOString().split('T')[0],
        open: parseFloat(open.toFixed(2)),
        close: parseFloat(close.toFixed(2)),
        high: parseFloat(high.toFixed(2)),
        low: parseFloat(low.toFixed(2)),
        volume: vol
      })
    }
    
    return data
  }

  // 渲染图表
  const renderChart = () => {
    switch (chartType) {
      case 'line':
        return (
          <ResponsiveContainer width="100