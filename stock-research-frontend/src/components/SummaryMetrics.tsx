import type { ScanRow } from '@/api'

export function SummaryMetrics({ rows, topSymbol }: { rows: ScanRow[]; topSymbol: string }) {
  const metrics = [
    ['Strong setups', rows.filter((row) => row.signal === 'STRONG').length],
    ['Watchlist', rows.filter((row) => row.signal === 'WATCH').length],
    ['Stocks scanned', rows.length],
    ['Top ranked', topSymbol],
  ]
  return (
    <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
      {metrics.map(([label, value]) => (
        <div key={label} className="border-t-2 border-foreground pt-2.5">
          <div className="font-mono text-[11px] uppercase text-muted-foreground">{label}</div>
          <div className="text-3xl font-bold">{value}</div>
        </div>
      ))}
    </div>
  )
}
