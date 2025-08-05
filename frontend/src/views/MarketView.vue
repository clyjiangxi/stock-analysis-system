<template>
  <div>
    <div class="index-bar">
      <div
        v-for="idx in indices"
        :key="idx.code"
        class="index-card"
        :class="{'up': idx.change > 0, 'down': idx.change < 0}"
      >
        <div class="index-name">{{ idx.name }}</div>
        <div class="index-code">{{ idx.code }}</div>
        <div class="index-value">{{ idx.price }}</div>
        <div class="index-change">{{ (idx.change * 100).toFixed(2) }}%</div>
      </div>
    </div>
    <el-card>
      <h2>行情展示</h2>
      <div class="add-stock-bar">
        <el-input v-model="newCode" placeholder="输入股票代码如600519" style="width:180px;margin-right:8px;" @keyup.enter="addStock" :disabled="addLoading" />
        <el-button type="primary" @click="addStock" :loading="addLoading">添加</el-button>
      </div>
      <el-divider>股票列表</el-divider>
      <el-table :data="stocksWithoutIndices" style="width: 100%" v-loading="marketLoading">
        <el-table-column type="expand">
          <template #default="props">
            <div style="padding: 10px 50px;">
              <p v-if="props.row">股票代码: {{ props.row.code }}</p>
              <p v-if="props.row">名称: {{ props.row.name?.toString() }}</p>
              <p v-if="props.row">当前价: {{ props.row.price?.toFixed(2) }}</p>
              <p v-if="props.row">涨跌幅: {{ (props.row.change * 100)?.toFixed(2) }}%</p>
              <el-button v-if="props.row" type="primary" size="small" @click="showHistory(props.row)">查看历史数据与分析</el-button>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="code" label="股票代码" width="120" />
        <el-table-column prop="name" label="名称" width="120" />
        <el-table-column prop="price" label="当前价">
          <template #default="{ row }">
            <span :class="[row.change > 0 ? 'up' : (row.change < 0 ? 'down' : '')]">{{ row.price ? row.price.toFixed(2) : '' }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="change" label="涨跌幅">
          <template #default="{ row }">
            <span :class="[row.change > 0 ? 'up' : (row.change < 0 ? 'down' : '')]">{{ (row.change * 100)?.toFixed(2) }}%</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="80">
          <template #default="{ row }">
            <el-button v-if="!indexCodes.includes(row.code)" type="danger" size="small" @click="removeStock(row.code)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-divider>数据分析与统计</el-divider>
      <el-card>
        <el-row :gutter="20">
          <el-col :span="12">
            <h3>涨幅榜</h3>
            <ul class="analysis-list">
              <li v-for="stock in gainers" :key="stock.code">
                <span class="name">{{ stock.name }} ({{ stock.code.split('.')[0] }})</span>
                <span :class="['value', stock.change > 0 ? 'up' : (stock.change < 0 ? 'down' : '')]">{{ (stock.change * 100)?.toFixed(2) }}%</span>
              </li>
            </ul>
          </el-col>
          <el-col :span="12">
            <h3>跌幅榜</h3>
            <ul class="analysis-list">
              <li v-for="stock in losers" :key="stock.code">
                <span class="name">{{ stock.name }} ({{ stock.code.split('.')[0] }})</span>
                <span :class="['value', stock.change > 0 ? 'up' : (stock.change < 0 ? 'down' : '')]">{{ (stock.change * 100)?.toFixed(2) }}%</span>
              </li>
            </ul>
          </el-col>
        </el-row>
      </el-card>

      <el-dialog v-model="historyDialogVisible" :title="`${currentStock.name} (${currentStock.code}) 历史数据与分析`" width="80%">
        <div v-if="historyLoading" v-loading="historyLoading" style="height: 200px; display: flex; justify-content: center; align-items: center;">加载中...</div>
        <div v-else-if="historyError" style="color: red;">{{ historyError }}</div>
        <div v-else>
          <h3>统计分析</h3>
          <el-radio-group v-model="selectedDays" size="small" @change="fetchHistoryData">
            <el-radio-button :value="60">近60天</el-radio-button>
            <el-radio-button :value="90">近90天</el-radio-button>
            <el-radio-button :value="180">近180天</el-radio-button>
          </el-radio-group>
          <el-descriptions :column="2" border>
            <el-descriptions-item label="总交易天数">{{ historyAnalysis.total_days }}</el-descriptions-item>
            <el-descriptions-item label="平均收盘价">{{ historyAnalysis.avg_close_price ? historyAnalysis.avg_close_price.toFixed(2) : '' }}</el-descriptions-item>
            <el-descriptions-item label="最高收盘价">{{ historyAnalysis.max_close_price ? historyAnalysis.max_close_price.toFixed(2) : '' }} ({{ historyAnalysis.max_close_price_date }})</el-descriptions-item>
            <el-descriptions-item label="最低收盘价">{{ historyAnalysis.min_close_price ? historyAnalysis.min_close_price.toFixed(2) : '' }} ({{ historyAnalysis.min_close_price_date }})</el-descriptions-item>
            <el-descriptions-item label="最大涨幅">{{ historyAnalysis.max_pct_chg ? historyAnalysis.max_pct_chg.toFixed(2) : '' }}%</el-descriptions-item>
            <el-descriptions-item label="最大跌幅">{{ historyAnalysis.min_pct_chg ? historyAnalysis.min_pct_chg.toFixed(2) : '' }}%</el-descriptions-item>
            <el-descriptions-item label="平均成交量">{{ historyAnalysis.avg_vol ? historyAnalysis.avg_vol.toFixed(2) : '' }}</el-descriptions-item>
            <el-descriptions-item label="最佳买入日期">{{ historyAnalysis.best_buy_date }}</el-descriptions-item>
            <el-descriptions-item label="最佳卖出日期">{{ historyAnalysis.best_sell_date }}</el-descriptions-item>
            <el-descriptions-item label="最大收益">{{ historyAnalysis.max_profit ? historyAnalysis.max_profit.toFixed(2) : '' }}</el-descriptions-item>
            <el-descriptions-item label="购买建议" :span="2">{{ historyAnalysis.advice }}</el-descriptions-item>
          </el-descriptions>
          <h3 style="margin-top: 20px;">历史K线与均线</h3>
          <v-chart v-if="historyData.length" :option="klineOption" autoresize style="height:400px;width:100%;margin-bottom:24px;" />
          <h3 style="margin-top: 20px;">历史数据</h3>
          <el-table :data="historyData" height="300" border style="width: 100%">
            <el-table-column prop="trade_date" label="交易日期" width="100"></el-table-column>
            <el-table-column prop="open" label="开盘" width="80">
              <template #default="{ row }">{{ row.open ? row.open.toFixed(2) : '' }}</template>
            </el-table-column>
            <el-table-column prop="close" label="收盘" width="80">
              <template #default="{ row }">{{ row.close ? row.close.toFixed(2) : '' }}</template>
            </el-table-column>
            <el-table-column prop="high" label="最高" width="80">
              <template #default="{ row }">{{ row.high ? row.high.toFixed(2) : '' }}</template>
            </el-table-column>
            <el-table-column prop="low" label="最低" width="80">
              <template #default="{ row }">{{ row.low ? row.low.toFixed(2) : '' }}</template>
            </el-table-column>
            <el-table-column prop="pre_close" label="昨收" width="80">
              <template #default="{ row }">{{ row.pre_close ? row.pre_close.toFixed(2) : '' }}</template>
            </el-table-column>
            <el-table-column prop="change" label="涨跌额" width="80">
              <template #default="{ row }">{{ row.change ? row.change.toFixed(2) : '' }}</template>
            </el-table-column>
            <el-table-column prop="pct_chg" label="涨跌幅" width="80">
              <template #default="{ row }">
                <span :class="[row.pct_chg > 0 ? 'up' : (row.pct_chg < 0 ? 'down' : '')]">{{ row.pct_chg ? row.pct_chg.toFixed(2) : '' }}%</span>
              </template>
            </el-table-column>
            <el-table-column prop="vol" label="成交量" width="100">
              <template #default="{ row }">{{ row.vol ? row.vol.toFixed(2) : '' }}</template>
            </el-table-column>
            <el-table-column prop="amount" label="成交额" width="100">
              <template #default="{ row }">{{ row.amount ? row.amount.toFixed(2) : '' }}</template>
            </el-table-column>
          </el-table>
        </div>
      </el-dialog>
    </el-card>
    <el-card style="margin-top: 24px;">
      <h3>模拟持仓盈亏</h3>
      <el-table :data="positionsWithProfit" style="width:100%">
        <el-table-column prop="code" label="股票代码" width="120"/>
        <el-table-column prop="name" label="名称" width="120"/>
        <el-table-column prop="buyPrice" label="买入价" width="100"/>
        <el-table-column prop="currentPrice" label="当前价" width="100"/>
        <el-table-column prop="amount" label="持仓数量" width="100"/>
        <el-table-column prop="profit" label="浮动盈亏">
          <template #default="{ row }">
            <span :style="{color: row.profit > 0 ? '#F56C6C' : (row.profit < 0 ? '#67C23A' : '#888')}" >{{ row.profit }}</span>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
import { useMarketData } from '@/services/market.js'
import { use } from 'echarts/core'
import VChart from 'vue-echarts'
import { LineChart, CandlestickChart, BarChart } from 'echarts/charts'
import { GridComponent, TooltipComponent, LegendComponent, DataZoomComponent } from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'
import { ElMessage, ElLoading } from 'element-plus'

use([LineChart, CandlestickChart, BarChart, GridComponent, TooltipComponent, LegendComponent, DataZoomComponent, CanvasRenderer])

const { stocks } = useMarketData()

const historyDialogVisible = ref(false)
const currentStock = ref({})
const historyData = ref([])
const historyAnalysis = ref({})
const historyLoading = ref(false)
const historyError = ref(null)
const selectedDays = ref(60)
const marketLoading = ref(true)

const defaultCodes = ['000001.SH','399001.SZ','399006.SZ','600519.SH','002607.SZ','600516.SH','600110.SH','300010.SZ','000981.SZ']
const indexCodes = ['000001', '399001', '399006']
const watchedCodes = ref([...defaultCodes])
const newCode = ref('')
const addLoading = ref(false)

const addStock = async () => {
  let code = newCode.value.trim()
  if (!code) {
    ElMessage.warning('请输入股票代码')
    return
  }
  if (!/^\d{6}$/.test(code)) {
    ElMessage.error('股票代码格式不正确，应为6位数字')
    return
  }
  if (/^6\d{5}$/.test(code)) code += '.SH'
  else if (/^(0|3)\d{5}$/.test(code)) code += '.SZ'
  else {
    ElMessage.error('仅支持沪深A股代码')
    return
  }
  if (watchedCodes.value.includes(code)) {
    ElMessage.info('该股票已在列表中')
    newCode.value = ''
    return
  }
  addLoading.value = true
  const loadingInstance = ElLoading.service({
    target: document.querySelector('.el-card'),
    text: '正在添加...',
    background: 'rgba(0,0,0,0.08)'
  })
  try {
    const resp = await fetch(`http://127.0.0.1:8000/api/stocks?codes=${code}`)
    const data = await resp.json()
    if (Array.isArray(data) && data.length > 0 && data[0].name !== '未知') {
      watchedCodes.value.push(code)
      ElMessage.success('添加成功')
    } else {
      ElMessage.error('未找到该股票，代码可能无效')
    }
  } catch (e) {
    ElMessage.error('网络或服务器错误，添加失败')
  } finally {
    addLoading.value = false
    loadingInstance.close()
    newCode.value = ''
  }
}

const removeStock = (code) => {
  if (indexCodes.includes(code.replace('.SH','').replace('.SZ',''))) {
    ElMessage.warning('指数不可删除')
    return
  }
  const idx = watchedCodes.value.indexOf(code.includes('.') ? code : code + '.SH')
  if (idx > -1) {
    watchedCodes.value.splice(idx, 1)
    ElMessage.success('已删除')
  }
}

const fetchMarketData = async () => {
  marketLoading.value = true
  const start = Date.now()
  try {
    const response = await fetch(`http://127.0.0.1:8000/api/stocks?codes=${watchedCodes.value.join(',')}`)
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`)
    }
    const data = await response.json()
    stocks.value = data.map(item => {
      return {
        code: item.ts_code.split('.')[0],
        name: item.name,
        price: item.price,
        change: item.change
      }
    })
  } catch (error) {
    ElMessage.error('获取市场数据失败')
  } finally {
    const elapsed = Date.now() - start
    setTimeout(() => { marketLoading.value = false }, Math.max(0, 500 - elapsed))
  }
}

// 首次加载时获取数据
fetchMarketData()

const stocksWithoutIndices = computed(() => {
  return stocks.value.filter(item => !indexCodes.includes(item.code))
})

const fetchHistoryData = async () => {
  if (!currentStock.value.code) return
  historyLoading.value = true
  historyError.value = null
  historyData.value = []
  historyAnalysis.value = {}
  let fullTsCode = currentStock.value.code
  if (currentStock.value.code.startsWith('6')) {
    fullTsCode = `${currentStock.value.code}.SH`
  } else if (currentStock.value.code.startsWith('0') || currentStock.value.code.startsWith('3')) {
    fullTsCode = `${currentStock.value.code}.SZ`
  }
  try {
    const response = await fetch(`http://127.0.0.1:8000/api/stock_history?ts_code=${fullTsCode}&days=${selectedDays.value}`)
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`)
    }
    const result = await response.json()
    if (result.error) {
      throw new Error(result.error)
    }
    historyData.value = result.history_data
    historyAnalysis.value = result.analysis
  } catch (error) {
    console.error("获取历史数据失败:", error)
    historyError.value = `获取历史数据失败: ${error.message}`
  } finally {
    historyLoading.value = false
  }
}

const showHistory = (stock) => {
  currentStock.value = stock
  selectedDays.value = 60
  historyDialogVisible.value = true
  fetchHistoryData()
}

// 计算涨幅榜
const gainers = computed(() => {
  return [...stocksWithoutIndices.value].sort((a, b) => b.change - a.change).slice(0, 5)
})

// 计算跌幅榜
const losers = computed(() => {
  return [...stocksWithoutIndices.value].sort((a, b) => a.change - b.change).slice(0, 5)
})

const indices = computed(() => {
  const indexCodes = ['000001', '399001', '399006']
  return stocks.value.filter(item => indexCodes.includes(item.code)).map(item => ({
    ...item,
    name:
      item.code === '000001' ? '上证指数' :
      item.code === '399001' ? '深证成指' :
      item.code === '399006' ? '创业板指' : item.name
  }))
})

const klineOption = computed(() => {
  if (!historyData.value.length) return {}
  const data = historyData.value.slice().reverse() // 时间正序
  const kData = data.map(item => [item.open, item.close, item.low, item.high])
  const dates = data.map(item => item.trade_date)
  const volData = data.map(item => item.vol)
  // 均线
  function calcMA(dayCount) {
    return data.map((item, idx, arr) => {
      if (idx < dayCount - 1) return '-'
      let sum = 0
      for (let i = 0; i < dayCount; i++) sum += arr[idx - i].close
      return (sum / dayCount).toFixed(2)
    })
  }
  return {
    tooltip: { trigger: 'axis' },
    legend: { data: ['K线', 'MA5', 'MA10', 'MA20', 'MA60'] },
    grid: { left: '8%', right: '8%', top: 40, bottom: 80 },
    xAxis: [{ type: 'category', data: dates, scale: true, boundaryGap: false }],
    yAxis: [{ scale: true, splitArea: { show: true } }],
    dataZoom: [{ type: 'inside', start: 60, end: 100 }, { show: true, type: 'slider', top: '90%' }],
    series: [
      { name: 'K线', type: 'candlestick', data: kData },
      { name: 'MA5', type: 'line', data: calcMA(5), smooth: true, lineStyle: { width: 1 } },
      { name: 'MA10', type: 'line', data: calcMA(10), smooth: true, lineStyle: { width: 1 } },
      { name: 'MA20', type: 'line', data: calcMA(20), smooth: true, lineStyle: { width: 1 } },
      { name: 'MA60', type: 'line', data: calcMA(60), smooth: true, lineStyle: { width: 1 } },
      { name: '成交量', type: 'bar', data: volData, yAxisIndex: 0, barWidth: '40%', itemStyle: { color: '#b0b0b0' } }
    ]
  }
})

watch(watchedCodes, fetchMarketData, { deep: true })

const positions = ref(JSON.parse(localStorage.getItem('positions') || '[]'))

const positionsWithProfit = computed(() => {
  return positions.value.map(pos => {
    const stock = stocks.value.find(s => s.code === pos.code)
    const currentPrice = stock ? stock.price : pos.buyPrice
    const name = stock ? stock.name : ''
    const profit = ((currentPrice - pos.buyPrice) * pos.amount).toFixed(2)
    return {
      ...pos,
      name,
      currentPrice: currentPrice ? currentPrice.toFixed(2) : '',
      profit
    }
  })
})

// 保证行情刷新时持仓盈亏也刷新
watch(stocks, () => {
  positions.value = JSON.parse(localStorage.getItem('positions') || '[]')
}, { immediate: true })
</script>

<style scoped>
.el-divider {
  margin: 24px 0;
}

.analysis-list {
  list-style: none;
  padding: 0;
}

.analysis-list li {
  display: flex;
  justify-content: space-between;
  padding: 5px 0;
  border-bottom: 1px solid var(--el-border-color-lighter);
}

.analysis-list li:last-child {
  border-bottom: none;
}

.analysis-list .name {
  flex-grow: 1;
}

.analysis-list .value {
  font-weight: bold;
}

.up {
  color: #F56C6C; /* Element Plus 红色 */
}

.down {
  color: #67C23A; /* Element Plus 绿色 */
}

.index-bar {
  display: flex;
  gap: 24px;
  margin-bottom: 24px;
  justify-content: space-evenly;
  align-items: stretch;
}
.index-card {
  background: var(--el-bg-color-overlay, #fff);
  border-radius: 16px;
  box-shadow: 0 4px 16px rgba(0,0,0,0.10);
  padding: 24px 40px;
  min-width: 200px;
  text-align: center;
  border: 1.5px solid var(--el-border-color-light, #e4e7ed);
  transition: box-shadow 0.25s, transform 0.18s, background 0.2s;
  cursor: pointer;
  user-select: none;
  position: relative;
}
.index-card:hover {
  box-shadow: 0 8px 32px rgba(0,0,0,0.18);
  transform: translateY(-4px) scale(1.04);
  background: var(--el-bg-color, #f5f7fa);
}
.index-card .index-name {
  font-size: 18px;
  font-weight: 600;
  color: var(--el-text-color-primary, #222);
  margin-bottom: 2px;
}
.index-card .index-code {
  font-size: 12px;
  color: var(--el-text-color-secondary, #888);
  margin-bottom: 8px;
}
.index-card .index-value {
  font-size: 32px;
  font-weight: bold;
  margin: 10px 0 6px 0;
  color: var(--el-text-color-primary, #222);
  letter-spacing: 1px;
  transition: color 0.2s, transform 0.2s;
}
.index-card .index-change {
  font-size: 16px;
  font-weight: bold;
  margin-top: 4px;
  transition: color 0.2s;
}
.index-card.up .index-value,
.index-card.up .index-change {
  color: #F56C6C;
}
.index-card.down .index-value,
.index-card.down .index-change {
  color: #67C23A;
}
.index-card:active {
  transform: scale(0.98);
}

.add-stock-bar {
  display: flex;
  align-items: center;
  margin-bottom: 12px;
  justify-content: flex-end;
}
</style>




 