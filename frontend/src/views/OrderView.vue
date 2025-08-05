<template>
  <div>
    <el-card>
      <h2>股票下单</h2>
      <el-form :model="form" label-width="80px" style="max-width: 400px;">
        <el-form-item label="股票代码">
          <el-input v-model="form.code" placeholder="如 600519" />
        </el-form-item>
        <el-form-item label="买卖方向">
          <el-select v-model="form.direction" placeholder="请选择">
            <el-option label="买入" value="buy" />
            <el-option label="卖出" value="sell" />
          </el-select>
        </el-form-item>
        <el-form-item label="数量">
          <el-input-number v-model="form.amount" :min="1" />
        </el-form-item>
        <el-form-item label="价格">
          <el-input-number v-model="form.price" :min="0" :step="0.01" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="submitOrder">下单</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 盈亏记录表格 -->
    <el-card style="margin-top: 24px;">
      <h3>盈亏记录</h3>
      <el-table :data="profitRecords" style="width: 100%" v-if="profitRecords.length">
        <el-table-column prop="code" label="股票代码" width="110" />
        <el-table-column prop="buyPrice" label="买入价" width="90" />
        <el-table-column prop="sellPrice" label="卖出价" width="90" />
        <el-table-column prop="amount" label="数量" width="70" />
        <el-table-column prop="buyFee" label="买入手续费" width="110" />
        <el-table-column prop="sellFee" label="卖出手续费" width="110" />
        <el-table-column prop="buyCost" label="买入总成本" width="110" />
        <el-table-column prop="sellIncome" label="卖出总收入" width="110" />
        <el-table-column prop="profit" label="盈亏" width="90" />
        <el-table-column prop="time" label="时间" width="170" />
      </el-table>
      <div v-else style="color: #888; padding: 16px;">暂无盈亏记录</div>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'
const form = ref({ code: '', direction: '', amount: 100, price: 0 })

// 手续费计算函数
function calcFee(price, amount, direction) {
  const commission = Math.max(price * amount * 0.0003, 5)
  const stampTax = direction === 'sell' ? price * amount * 0.001 : 0
  return commission + stampTax
}

// 持仓本地存储
const positions = ref(JSON.parse(localStorage.getItem('positions') || '[]'))
// 盈亏记录本地存储
const profitRecords = ref(JSON.parse(localStorage.getItem('profitRecords') || '[]'))

const submitOrder = () => {
  if (!form.value.code || !form.value.direction || !form.value.amount || !form.value.price) {
    alert('请填写完整的下单信息')
    return
  }
  if (form.value.direction === 'buy') {
    // 买入时记录手续费
    const buyFee = calcFee(form.value.price, form.value.amount, 'buy')
    positions.value.push({
      code: form.value.code,
      buyPrice: form.value.price,
      amount: form.value.amount,
      buyFee
    })
    alert(`下单：${form.value.code} 买入 ${form.value.amount}股 @${form.value.price}\n手续费：${buyFee.toFixed(2)}元`)
  } else if (form.value.direction === 'sell') {
    // 卖出时计算盈亏
    const pos = positions.value.find(p => p.code === form.value.code)
    if (!pos) {
      alert('未找到该股票的持仓，无法卖出')
      return
    }
    const sellFee = calcFee(form.value.price, pos.amount, 'sell')
    const buyCost = pos.buyPrice * pos.amount + pos.buyFee
    const sellIncome = form.value.price * pos.amount - sellFee
    const profit = sellIncome - buyCost
    const now = new Date()
    const timeStr = `${now.getFullYear()}-${String(now.getMonth()+1).padStart(2,'0')}-${String(now.getDate()).padStart(2,'0')} ${String(now.getHours()).padStart(2,'0')}:${String(now.getMinutes()).padStart(2,'0')}:${String(now.getSeconds()).padStart(2,'0')}`
    // 保存盈亏记录
    profitRecords.value.unshift({
      code: pos.code,
      buyPrice: pos.buyPrice,
      sellPrice: form.value.price,
      amount: pos.amount,
      buyFee: pos.buyFee.toFixed(2),
      sellFee: sellFee.toFixed(2),
      buyCost: buyCost.toFixed(2),
      sellIncome: sellIncome.toFixed(2),
      profit: profit.toFixed(2),
      time: timeStr
    })
    localStorage.setItem('profitRecords', JSON.stringify(profitRecords.value))
    alert(`卖出：${form.value.code} 卖出 ${pos.amount}股 @${form.value.price}\n买入总成本：${buyCost.toFixed(2)}元\n卖出总收入：${sellIncome.toFixed(2)}元\n本次盈亏（含手续费）：${profit.toFixed(2)}元`)
    // 移除持仓
    positions.value = positions.value.filter(p => p.code !== form.value.code)
  }
  localStorage.setItem('positions', JSON.stringify(positions.value))
}
</script> 