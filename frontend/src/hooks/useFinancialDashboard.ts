// frontend/src/hooks/useFinancialDashboard.ts
import { useEffect, useState } from 'react'
import { useQueryClient } from '@tanstack/react-query'

export interface FinancialUpdate {
  segment: string
  revenue_forecast_change: number
  operating_profit_change: number
  saroic_before: number
  saroic_after: number
  ermi: number
  rdc: number
  timestamp: string
}

export function useFinancialDashboard() {
  const [updates, setUpdates] = useState<FinancialUpdate[]>([])
  const [isConnected, setIsConnected] = useState(false)
  const queryClient = useQueryClient()

  useEffect(() => {
    const ws = new WebSocket('ws://localhost:8000/ws/dashboard')

    // ping を定期送信して接続維持(後片付けで止めるため、外側で作る)
    const pingInterval = setInterval(() => {
      if (ws.readyState === WebSocket.OPEN) {
        ws.send('ping')
      }
    }, 30000)

    ws.onopen = () => setIsConnected(true)

    ws.onmessage = (event) => {
      const message = JSON.parse(event.data)
      if (message.type === 'financial_update') {
        const update = message.data as FinancialUpdate
        setUpdates((prev) => [update, ...prev].slice(0, 100))
        // TanStack Query のキャッシュ無効化で関連クエリ再フェッチ
        queryClient.invalidateQueries({ queryKey: ['saroic', update.segment] })
      }
    }

    ws.onclose = () => setIsConnected(false)

    return () => {
      clearInterval(pingInterval)
      ws.close()
    }
  }, [queryClient])

  return { updates, isConnected }
}
