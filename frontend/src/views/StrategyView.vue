<template>
  <div>
    <el-card class="box-card">
      <template #header>
        <div class="card-header">
          <span>创建新策略</span>
        </div>
      </template>
      <el-form :model="newStrategy" label-width="120px">
        <el-form-item label="股票代码">
          <el-input v-model="newStrategy.code" placeholder="例如: 600519"></el-input>
        </el-form-item>
        <el-form-item label="操作">
          <el-radio-group v-model="newStrategy.action">
            <el-radio-button :value="'buy'">买入</el-radio-button>
            <el-radio-button :value="'sell'">卖出</el-radio-button>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="数量">
          <el-input-number v-model="newStrategy.quantity" :min="100" :step="100"></el-input-number>
        </el-form-item>
        <el-form-item label="触发条件">
          <el-select v-model="newStrategy.trigger.type" placeholder="请选择触发类型">
            <el-option label="价格低于" value="price_lt"></el-option>
            <el-option label="价格高于" value="price_gt"></el-option>
          </el-select>
        </el-form-item>
        <el-form-item v-if="newStrategy.trigger.type" label="触发价格">
          <el-input-number v-model="newStrategy.trigger.value" :precision="2" :step="0.01"></el-input-number>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="add">创建策略</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card class="box-card" style="margin-top: 20px;">
      <template #header>
        <div class="card-header">
          <span>当前策略</span>
        </div>
      </template>
      <el-table :data="strategies" style="width: 100%">
        <el-table-column prop="code" label="股票代码"></el-table-column>
        <el-table-column prop="action" label="操作">
          <template #default="{ row }">
            {{ row.action === 'buy' ? '买入' : '卖出' }}
          </template>
        </el-table-column>
        <el-table-column prop="quantity" label="数量"></el-table-column>
        <el-table-column label="触发条件">
          <template #default="{ row }">
            {{ row.trigger.type === 'price_lt' ? '价格低于' : '价格高于' }} {{ row.trigger.value }}
          </template>
        </el-table-column>
        <el-table-column label="操作">
          <template #default="{ row }">
            <el-button type="danger" size="small" @click="remove(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useStrategyStore } from '@/store/strategy.js'
import { storeToRefs } from 'pinia'

const store = useStrategyStore()
const { strategies } = storeToRefs(store)

const newStrategy = ref({
  code: '',
  action: 'buy',
  quantity: 100,
  trigger: {
    type: '',
    value: 0
  }
})

const add = () => {
  store.addStrategy(newStrategy.value)
  newStrategy.value = {
    code: '',
    action: 'buy',
    quantity: 100,
    trigger: {
      type: '',
      value: 0
    }
  }
}

const remove = (id) => {
  store.removeStrategy(id)
}
</script> 