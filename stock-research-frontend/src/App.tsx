import { useCallback, useEffect, useState, type FormEvent } from 'react'
import { scan, type ScanRow } from '@/api'
import { AiBrief } from '@/components/AiBrief'
import { PriceChart } from '@/components/PriceChart'
import { SignalBoard } from '@/components/SignalBoard'
import { SummaryMetrics } from '@/components/SummaryMetrics'
import { Button } from '@/components/ui/button'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Textarea } from '@/components/ui/textarea'

const DEFAULT_SYMBOLS = 'RELIANCE, TCS, INFY, HDFCBANK'
const RULES = ['EMA20 / SMA50 / SMA200', 'RSI14 / MACD 12,26,9', 'Volume vs 20-day average', 'ATR14 volatility context']
const SCORABLE = ['STRONG', 'WATCH', 'SKIP']

export default function App() {
  const [symbols, setSymbols] = useState(DEFAULT_SYMBOLS)
  const [rows, setRows] = useState<ScanRow[]>([])
  const [selected, setSelected] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)
  const [scanId, setScanId] = useState(0)

  const runScan = useCallback(async (input: string) => {
    setLoading(true)
    setError('')
    try {
      const result = await scan(input)
      setRows(result.rows)
      setSelected(result.rows.find((row) => SCORABLE.includes(row.signal))?.symbol ?? '')
      setScanId((id) => id + 1)
    } catch (reason) {
      setError((reason as Error).message)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    void runScan(DEFAULT_SYMBOLS)
  }, [runScan])

  function submit(event: FormEvent) {
    event.preventDefault()
    void runScan(symbols)
  }

  const valid = rows.filter((row) => SCORABLE.includes(row.signal))

  return (
    <div className="min-h-screen md:flex">
      <aside className="space-y-6 bg-[#173b35] p-5 text-[#eff8ed] md:w-72 md:shrink-0">
        <form onSubmit={submit} className="space-y-3">
          <h2 className="pt-4 text-lg font-semibold">Scan controls</h2>
          <label className="block text-sm" htmlFor="symbols">NSE symbols</label>
          <Textarea id="symbols" rows={4} value={symbols} onChange={(event) => setSymbols(event.target.value)} className="bg-background text-foreground" />
          <Button type="submit" className="w-full" disabled={loading}>{loading ? 'Reading the market…' : 'Run scan'}</Button>
        </form>
        <div className="space-y-2 border-t border-[#eff8ed]/25 pt-5 text-sm">
          <div className="font-semibold">Rules</div>
          {RULES.map((rule) => <p key={rule} className="text-[#eff8ed]/70">{rule}</p>)}
        </div>
      </aside>

      <main className="min-w-0 flex-1 space-y-6 p-6 md:p-12">
        <header className="space-y-2">
          <div className="font-mono text-xs uppercase tracking-widest text-primary">NSE / Systematic swing research</div>
          <h1 className="text-5xl font-bold tracking-tight">Swing Desk</h1>
          <p className="text-sm text-muted-foreground">A repeatable daily scan for 1-5 day trades and 1-3 month positions.</p>
        </header>

        {error && <p role="alert" className="rounded-md bg-destructive/10 p-3 text-sm text-destructive">{error}</p>}

        {rows.length > 0 && (
          <>
            <SummaryMetrics rows={rows} topSymbol={valid[0]?.symbol ?? '-'} />
            <section className="space-y-3">
              <h2 className="text-3xl font-bold tracking-tight">Signal board</h2>
              <SignalBoard rows={rows} />
            </section>
          </>
        )}

        {selected && (
          <section className="space-y-3">
            <label className="block text-sm" htmlFor="inspect">Inspect a symbol</label>
            <Select value={selected} onValueChange={setSelected}>
              <SelectTrigger id="inspect" className="w-full bg-card"><SelectValue /></SelectTrigger>
              <SelectContent>
                {valid.map((row) => <SelectItem key={row.symbol} value={row.symbol}>{row.symbol}</SelectItem>)}
              </SelectContent>
            </Select>
            <PriceChart key={scanId} symbol={selected} />
            <AiBrief key={`brief-${scanId}`} symbols={valid.map((row) => row.symbol)} />
          </section>
        )}

        <p className="text-sm text-muted-foreground">
          Research tool only. Signals use completed daily bars and are rule-based screening outputs, not investment advice.
          Validate liquidity, news, levels, and risk before acting.
        </p>
      </main>
    </div>
  )
}
