<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { fetchTelemetry, type TelemetryReading } from '../api'

const readings = ref<TelemetryReading[]>([])
const devices = ref<{ device_id: string; last_ts: number; count: number }[]>([])
const selected = ref('')
const loading = ref(false)
const error = ref('')
let timer: number | undefined

async function load() {
  loading.value = true
  error.value = ''
  try {
    const data = await fetchTelemetry(selected.value, 60)
    readings.value = data.readings
    devices.value = data.devices
    if (!selected.value && data.devices.length) selected.value = data.devices[0].device_id
  } catch (e: any) {
    error.value = e.message || String(e)
  } finally {
    loading.value = false
  }
}

function pad(n: number): string {
  return String(n).padStart(2, '0')
}

// 传感数据时间戳：完整到秒（MM-DD HH:mm:ss），历史表格列宽也放得下
function fmtTime(ts: number): string {
  const d = new Date(ts)
  return `${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`
}

// 温度迷你折线（纯 SVG，取最近 20 个点）
function tempPath(): string {
  const pts = readings.value.slice(0, 20).reverse()
  if (pts.length < 2) return ''
  const temps = pts.map((r) => r.temp)
  const min = Math.min(...temps) - 0.5
  const max = Math.max(...temps) + 0.5
  const w = 260, h = 50
  return temps
    .map((t, i) => {
      const x = (i / (temps.length - 1)) * w
      const y = h - ((t - min) / (max - min || 1)) * h
      return `${i === 0 ? 'M' : 'L'}${x.toFixed(1)},${y.toFixed(1)}`
    })
    .join(' ')
}

onMounted(() => {
  load()
  timer = window.setInterval(load, 5000) // 5 秒轮询
})
onUnmounted(() => {
  if (timer) window.clearInterval(timer)
})
</script>

<template>
  <div class="sensor">
    <div class="bar">
      <span class="title">实时监测 · ESP32 温湿度</span>
      <select v-model="selected" @change="load">
        <option value="">全部设备</option>
        <option v-for="d in devices" :key="d.device_id" :value="d.device_id">
          {{ d.device_id }} ({{ d.count }})
        </option>
      </select>
      <button @click="load" :disabled="loading">{{ loading ? '…' : '刷新' }}</button>
    </div>

    <div v-if="error" class="err">加载失败: {{ error }}</div>

    <template v-else-if="readings.length">
      <div class="latest">
        <div class="metric">
          <span class="label">温度</span>
          <span class="val">{{ readings[0].temp.toFixed(1) }}<small>°C</small></span>
        </div>
        <div class="metric">
          <span class="label">湿度</span>
          <span class="val">{{ readings[0].hum.toFixed(0) }}<small>%</small></span>
        </div>
        <div class="metric time">
          <span class="label">最后更新</span>
          <span class="val-sm">{{ fmtTime(readings[0].ts) }}</span>
        </div>
      </div>

      <div class="trend">
        <div class="trend-title">温度趋势（最近 {{ Math.min(readings.length, 20) }} 点）</div>
        <svg viewBox="0 0 260 50" preserveAspectRatio="none">
          <path :d="tempPath()" fill="none" stroke="#2563eb" stroke-width="1.5" />
        </svg>
      </div>

      <div class="history">
        <div class="hrow hhead"><span>时间</span><span>温度</span><span>湿度</span></div>
        <div v-for="r in readings.slice(0, 8)" :key="r.ts" class="hrow">
          <span>{{ fmtTime(r.ts) }}</span>
          <span>{{ r.temp.toFixed(1) }}°C</span>
          <span>{{ r.hum.toFixed(0) }}%</span>
        </div>
      </div>
    </template>

    <div v-else class="empty">暂无数据 —— 等待 ESP32 上报（固件默认 30 分钟一次）…</div>
  </div>
</template>

<style scoped>
.sensor { display: flex; flex-direction: column; height: 100%; padding: 12px; gap: 10px; overflow: auto; font-size: 13px; }
.bar { display: flex; align-items: center; gap: 8px; }
.bar .title { font-weight: 600; flex: 1; }
.bar select, .bar button { padding: 4px 8px; border: 1px solid #ccc; border-radius: 5px; background: #fff; cursor: pointer; }
.latest { display: flex; gap: 10px; }
.metric { flex: 1; background: #f3f4f6; border-radius: 8px; padding: 10px; display: flex; flex-direction: column; gap: 4px; }
.metric .label { color: #666; font-size: 12px; }
.metric .val { font-size: 26px; font-weight: 600; color: #1f2937; }
.metric .val small { font-size: 13px; font-weight: 400; margin-left: 2px; }
.metric.time .val-sm { font-size: 14px; font-variant-numeric: tabular-nums; }
.trend { border: 1px solid #eee; border-radius: 8px; padding: 8px; }
.trend-title { font-size: 12px; color: #666; margin-bottom: 6px; }
.trend svg { width: 100%; height: 50px; }
.history { border: 1px solid #eee; border-radius: 8px; overflow: hidden; }
.hrow { display: grid; grid-template-columns: 1fr 1fr 1fr; padding: 5px 8px; border-bottom: 1px solid #f3f4f6; }
.hrow:last-child { border-bottom: none; }
.hhead { background: #f9fafb; color: #666; font-size: 12px; }
.empty { color: #999; text-align: center; padding: 30px 10px; }
.err { color: #b91c1c; background: #fef2f2; padding: 8px; border-radius: 6px; }
</style>
