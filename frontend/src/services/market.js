import { ref } from 'vue'

const stocks = ref([])

const fetchMarketData = async () => {
  try {
    // 替换为您的后端服务地址
    const response = await fetch('http://127.0.0.1:8000/api/stocks?codes=000001.SH,399001.SZ,399006.SZ,600519.SH,002607.SZ,600516.SH,600110.SH,300010.SZ,000981.SZ')
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`)
    }
    const data = await response.json()
    console.log("从后端获取到的原始数据:", data)
    stocks.value = data.map(item => {
      // console.log("正在处理的股票数据项:", item) // 添加这一行
      return {
        code: item.ts_code.split('.')[0], // 提取股票代码
        name: item.name,
        price: item.price,
        change: item.change
      }
    })
  } catch (error) {
    console.error("获取市场数据失败:", error)
  }
}

// 首次加载时获取数据
fetchMarketData()

// 每隔一段时间更新数据
setInterval(fetchMarketData, 5000) // 每5秒更新一次

export const useMarketData = () => {
  return { stocks }
}
