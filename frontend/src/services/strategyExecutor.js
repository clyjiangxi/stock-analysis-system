import { useStrategyStore } from '@/store/strategy.js'
import { useOrderHistoryStore } from '@/store/orderHistory.js'
import { useMarketData } from './market.js'

export function startStrategyExecutor() {
  const strategyStore = useStrategyStore()
  const orderHistoryStore = useOrderHistoryStore()
  const { stocks } = useMarketData()

  setInterval(() => {
    const activeStrategies = strategyStore.strategies
    if (activeStrategies.length === 0) return

    const marketPrices = stocks.value.reduce((acc, stock) => {
      acc[stock.code] = stock.price
      return acc
    }, {})

    activeStrategies.forEach(strategy => {
      const currentPrice = marketPrices[strategy.code]
      if (!currentPrice) return

      let triggered = false
      if (strategy.trigger.type === 'price_lt' && currentPrice < strategy.trigger.value) {
        triggered = true
      } else if (strategy.trigger.type === 'price_gt' && currentPrice > strategy.trigger.value) {
        triggered = true
      }

      if (triggered) {
        orderHistoryStore.addOrder({
          time: new Date().toLocaleString(),
          code: strategy.code,
          direction: strategy.action === 'buy' ? '买入' : '卖出',
          amount: strategy.quantity,
          price: currentPrice,
          status: '已成交 (策略)',
        })
        // Once triggered, remove the strategy to prevent re-triggering
        strategyStore.removeStrategy(strategy.id)
      }
    })
  }, 3000) // Check every 3 seconds
}
