import { useState } from 'react'
import Markdown from 'react-markdown'
import { brief } from '@/api'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'

export function AiBrief({ symbols }: { symbols: string[] }) {
  const [text, setText] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  async function generate() {
    setLoading(true)
    setError('')
    try {
      setText((await brief(symbols)).brief)
    } catch (reason) {
      setError((reason as Error).message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-3">
      <Button onClick={generate} disabled={loading}>{loading ? 'Writing…' : 'Generate AI desk brief'}</Button>
      {error && <p className="text-sm text-destructive">{error}</p>}
      {text && (
        <Card>
          <CardContent className="text-sm leading-relaxed [&_ul]:list-disc [&_ul]:pl-5">
            <Markdown>{text}</Markdown>
          </CardContent>
        </Card>
      )}
    </div>
  )
}
