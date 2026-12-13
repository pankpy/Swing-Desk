import type { ScanRow, Signal } from '@/api'
import { Badge } from '@/components/ui/badge'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'

const SIGNAL_STYLES: Record<Signal, string> = {
  STRONG: 'bg-[#b6e3c1] text-[#17221f]',
  WATCH: 'bg-[#f7d9a8] text-[#17221f]',
  SKIP: 'bg-muted text-muted-foreground',
  ERROR: 'bg-destructive/10 text-destructive',
  'NOT FOUND': 'bg-destructive/10 text-destructive',
}

const COLUMNS = ['Symbol', 'Signal', '1-5 day /9', '1-3 month /10', 'Price', 'Day %', 'RSI', 'ATR %', 'Vol x', 'As of', 'Read']

const show = (value: number | null, format: (value: number) => string) => (value === null ? '-' : format(value))
const rupees = new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR' })

export function SignalBoard({ rows }: { rows: ScanRow[] }) {
  return (
    <div className="rounded-md border bg-card">
      <Table>
        <TableHeader>
          <TableRow>
            {COLUMNS.map((column) => (
              <TableHead key={column}>{column}</TableHead>
            ))}
          </TableRow>
        </TableHeader>
        <TableBody>
          {rows.map((row) => (
            <TableRow key={row.symbol}>
              <TableCell className="font-medium">{row.symbol}</TableCell>
              <TableCell><Badge className={SIGNAL_STYLES[row.signal]}>{row.signal}</Badge></TableCell>
              <TableCell className="text-right tabular-nums">{row.short_score}</TableCell>
              <TableCell className="text-right tabular-nums">{row.positional_score}</TableCell>
              <TableCell className="text-right tabular-nums">{show(row.price, (v) => rupees.format(v))}</TableCell>
              <TableCell className="text-right tabular-nums">{show(row.change_pct, (v) => `${v >= 0 ? '+' : ''}${v.toFixed(2)}%`)}</TableCell>
              <TableCell className="text-right tabular-nums">{show(row.rsi, (v) => v.toFixed(1))}</TableCell>
              <TableCell className="text-right tabular-nums">{show(row.atr_pct, (v) => `${v.toFixed(2)}%`)}</TableCell>
              <TableCell className="text-right tabular-nums">{show(row.volume_ratio, (v) => `${v.toFixed(2)}x`)}</TableCell>
              <TableCell>{row.as_of ?? '-'}</TableCell>
              <TableCell className="min-w-56 whitespace-normal">{[row.reason, ...row.warnings].join(' ')}</TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </div>
  )
}
