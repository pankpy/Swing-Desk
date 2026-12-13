export type Signal = 'STRONG' | 'WATCH' | 'SKIP' | 'ERROR' | 'NOT FOUND'

export interface ScanRow {
  symbol: string
  signal: Signal
  reason: string
  short_score: number
  short_max_score: number
  positional_score: number
  positional_max_score: number
  price: number | null
  change_pct: number | null
  rsi: number | null
  atr_pct: number | null
  volume_ratio: number | null
  as_of: string | null
  warnings: string[]
}

export interface PriceBar {
  time: string
  open: number
  high: number
  low: number
  close: number
  volume: number
}

async function request<T>(url: string, init?: RequestInit): Promise<T> {
  const response = await fetch(url, init)
  if (!response.ok) {
    const body = await response.json().catch(() => null)
    const detail = typeof body?.detail === 'string' ? body.detail : `Request failed (${response.status}). Is the backend running?`
    throw new Error(detail)
  }
  return response.json()
}

export const scan = (symbols: string) =>
  request<{ rows: ScanRow[] }>(`/api/v1/scan?symbols=${encodeURIComponent(symbols)}`)

export const history = (symbol: string, signal?: AbortSignal) =>
  request<{ bars: PriceBar[] }>(`/api/v1/stocks/${encodeURIComponent(symbol)}/history`, { signal })

export const brief = (symbols: string[]) =>
  request<{ brief: string; model: string }>('/api/v1/brief', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ symbols }),
  })
