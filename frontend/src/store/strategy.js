import { defineStore } from 'pinia'

export const useStrategyStore = defineStore('strategy', {
  state: () => ({
    strategies: [],
  }),
  actions: {
    addStrategy(strategy) {
      this.strategies.push({ ...strategy, id: Date.now() })
    },
    removeStrategy(id) {
      this.strategies = this.strategies.filter(s => s.id !== id)
    },
  },
})
