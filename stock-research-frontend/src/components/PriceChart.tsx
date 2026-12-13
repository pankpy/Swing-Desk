import { CandlestickSeries, createChart } from 'lightweight-charts'
import { useEffect, useRef, useState } from 'react'
import { history } from '@/api'

export function PriceChart({ symbol }: { symbol: string }) {
  const container = useRef<HTMLDivElement>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    const chart = createChart(container.current!, { autoSize: true })
    const series = chart.addSeries(CandlestickSeries, {
      upColor: '#2e8b68', wickUpColor: '#2e8b68', downColor: '#e5533d', wickDownColor: '#e5533d', borderVisible: false,
    })
    const controller = new AbortController()
    setError('')
    history(symbol, controller.signal)
      .then(({ bars }) => {
        series.setData(bars)
        chart.timeScale().fitContent()
      })
      .catch((reason: Error) => {
        if (!controller.signal.aborted) setError(reason.message)
      })
    return () => {
      controller.abort()
      chart.remove()
    }
  }, [symbol])

  return (
    <div>
      {error && <p className="mb-2 text-sm text-destructive">{error}</p>}
      <div ref={container} className="h-[430px] overflow-hidden rounded-md border" aria-label={`${symbol} daily price chart`} />
    </div>
  )
}
