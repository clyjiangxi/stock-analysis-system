<template>
  <el-card>
    <h2>订单历史</h2>
    <el-table :data="orders" style="width: 100%">
      <el-table-column prop="time" label="时间" width="180" />
      <el-table-column prop="code" label="股票代码" width="120" />
      <el-table-column prop="direction" label="方向" width="80" />
      <el-table-column prop="amount" label="数量" width="80" />
      <el-table-column prop="price" label="价格" width="100" />
      <el-table-column prop="status" label="状态" />
    </el-table>
  </el-card>
</template>

<script setup>
import { useOrderHistoryStore } from '@/store/orderHistory.js'
import { storeToRefs } from 'pinia'

const store = useOrderHistoryStore()
const { orders } = storeToRefs(store)
</script> 