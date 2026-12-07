// api.ts - 封装 /api/graph 与 /api/chat 的 SSE 流（fetch + ReadableStream 解析 POST SSE）

export async function fetchGraph(): Promise<any> {
  const r = await fetch('/api/graph')
  return r.json()
}

export interface TelemetryReading {
  device_id: string
  temp: number
  hum: number
  ts: number
}

export async function fetchTelemetry(deviceId = '', limit = 30): Promise<{
  readings: TelemetryReading[]
  devices: { device_id: string; last_ts: number; count: number }[]
}> {
  const q = new URLSearchParams({ limit: String(limit) })
  if (deviceId) q.set('device_id', deviceId)
  const r = await fetch('/api/telemetry?' + q.toString())
  return r.json()
}

export interface ChatHandlers {
  onToken: (t: string) => void
  onCitation: (chunks: any[]) => void
  onHighlight: (deviceIds: string[]) => void
  onDone: (meta: any) => void
  onError: (msg: string) => void
}

function parseEvent(raw: string): { event: string; data: string } | null {
  let event = 'message'
  let data = ''
  // sse-starlette 输出 CRLF，按 /\r?\n/ 分行再逐行 trim
  for (const line of raw.split(/\r?\n/)) {
    if (line.startsWith('event:')) event = line.slice(6).trim()
    else if (line.startsWith('data:')) data += line.slice(5).trim()
  }
  if (!data) return null
  return { event, data }
}

export async function chatStream(
  question: string,
  deviceId: string,
  h: ChatHandlers
): Promise<void> {
  const r = await fetch('/api/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question, device_id: deviceId }),
  })
  if (!r.body) return
  const reader = r.body.getReader()
  const dec = new TextDecoder()
  let buf = ''
  while (true) {
    const { done, value } = await reader.read()
    if (done) break
    buf += dec.decode(value, { stream: true })
    // SSE 事件分隔符兼容 CRLF(\r\n\r\n) 与 LF(\n\n)：
    // sse-starlette 实际输出 CRLF，只按 '\n\n' 切会一个事件都收不到。
    let m: RegExpExecArray | null
    while ((m = /\r?\n\r?\n/.exec(buf)) !== null) {
      const raw = buf.slice(0, m.index)
      buf = buf.slice(m.index + m[0].length)
      const ev = parseEvent(raw)
      if (!ev) continue
      const d = JSON.parse(ev.data)
      if (ev.event === 'token') h.onToken(d.text)
      else if (ev.event === 'citation') h.onCitation(d.chunks)
      else if (ev.event === 'highlight') h.onHighlight(d.device_ids)
      else if (ev.event === 'done') h.onDone(d)
      else if (ev.event === 'error') h.onError(d.message)
    }
  }
}
