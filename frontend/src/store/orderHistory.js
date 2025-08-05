import { defineStore } from 'pinia'

export const useOrderHistoryStore = defineStore('orderHistory', {
  state: () => ({
    orders: [
      { time: '2024-06-01 09:30', code: '600519', direction: '买入', amount: 100, price: 1800, status: '已成交' },
      { time: '2024-06-01 10:00', code: '000001', direction: '卖出', amount: 200, price: 15.2, status: '已撤单' },
    ],
  }),
  actions: {
    addOrder(order) {
      this.orders.unshift(order)
    },
  },
})
