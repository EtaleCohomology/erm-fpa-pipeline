// frontend/src/components/RealtimeDashboard.tsx
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts'
import { useFinancialDashboard } from '@/hooks/useFinancialDashboard'

export function RealtimeDashboard() {
  const { updates, isConnected } = useFinancialDashboard()

  const latest = updates[0]
  const chartData = updates.slice(0, 30).reverse().map((u) => ({
    time: new Date(u.timestamp).toLocaleTimeString(),
    saroic: u.saroic_after * 100,
  }))

  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-4 p-6">
      <div className="col-span-full flex items-center gap-2">
        <Badge variant={isConnected ? 'default' : 'destructive'}>
          {isConnected ? '🟢 リアルタイム接続中' : '🔴 切断'}
        </Badge>
        {latest && (
          <span className="text-sm text-muted-foreground">
            最終更新: {new Date(latest.timestamp).toLocaleString()}
          </span>
        )}
      </div>

      <Card>
        <CardHeader>
          <CardTitle>SAROIC(リスク調整後セグメント ROIC)</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-4xl font-bold">
            {latest ? `${(latest.saroic_after * 100).toFixed(2)}%` : '—'}
          </div>
          {latest && (
            <div className="text-sm text-muted-foreground mt-2">
              前: {(latest.saroic_before * 100).toFixed(2)}%
              {' → '}
              <span
                className={
                  latest.saroic_after > latest.saroic_before
                    ? 'text-green-600'
                    : 'text-red-600'
                }
              >
                {(
                  (latest.saroic_after - latest.saroic_before) *
                  100
                ).toFixed(2)}
                pt
              </span>
            </div>
          )}
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>ERMI(統合反映速度)</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-4xl font-bold">
            {latest ? latest.ermi.toFixed(3) : '—'}
          </div>
          <div className="text-sm text-muted-foreground mt-2">
            ≒ 反映日数 {latest ? (1 / latest.ermi).toFixed(0) : '—'} 日
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>RDC(意思決定信頼度)</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-4xl font-bold">
            {latest ? latest.rdc.toFixed(2) : '—'}
          </div>
          <div className="text-sm text-muted-foreground mt-2">
            業界推奨水準 0.50 以上
          </div>
        </CardContent>
      </Card>

      <Card className="col-span-full">
        <CardHeader>
          <CardTitle>SAROIC リアルタイム推移</CardTitle>
        </CardHeader>
        <CardContent>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={chartData}>
              <XAxis dataKey="time" />
              <YAxis />
              <Tooltip />
              <Line type="monotone" dataKey="saroic" stroke="#2563eb" strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>
    </div>
  )
}
