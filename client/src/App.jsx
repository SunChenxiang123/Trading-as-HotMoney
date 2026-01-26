import React, { useState } from 'react'
import { Layout, Menu } from 'antd'
import StockChart from './components/StockChart'
import ChatBot from './components/ChatBot'

const { Header, Sider, Content } = Layout

function App() {
  const [activeKey, setActiveKey] = useState('1')

  const handleMenuClick = (e) => {
    setActiveKey(e.key)
  }

  return (
    <Layout className="app-container">
      <Header className="header">
        <h1 style={{ margin: 0, fontSize: '20px' }}>A股行情分析Agent</h1>
      </Header>
      <Layout>
        <Sider width={200} className="sidebar">
          <Menu
            mode="inline"
            selectedKeys={[activeKey]}
            onClick={handleMenuClick}
            style={{ height: '100%', borderRight: 0 }}
          >
            <Menu.Item key="1" icon={<span>📊</span>}>
              行情可视化
            </Menu.Item>
            <Menu.Item key="2" icon={<span>💬</span>}>
              AI助手
            </Menu.Item>
          </Menu>
        </Sider>
        <Content className="main-content">
          {activeKey === '1' && <StockChart />}
          {activeKey === '2' && <ChatBot />}
        </Content>
      </Layout>
    </Layout>
  )
}

export default App