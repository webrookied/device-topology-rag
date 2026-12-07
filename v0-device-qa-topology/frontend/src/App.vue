<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import TopoGraph from './components/TopoGraph.vue'
import ChatPanel from './components/ChatPanel.vue'
import SensorPanel from './components/SensorPanel.vue'

const selectedDevice = ref<{ id: string; name: string } | null>(null)
const rightTab = ref<'sensor' | 'chat'>('sensor')

// 顶栏实时时钟：每秒刷新，本地时间 YYYY-MM-DD HH:mm:ss
const now = ref(new Date())
let clockTimer: number | undefined
const clockText = computed(() => {
  const d = now.value
  const p = (n: number) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}:${p(d.getSeconds())}`
})

onMounted(() => {
  clockTimer = window.setInterval(() => { now.value = new Date() }, 1000)
})
onUnmounted(() => {
  if (clockTimer) window.clearInterval(clockTimer)
})

function onSelect(d: any) {
  selectedDevice.value = { id: d.id, name: d.data.name }
  rightTab.value = 'chat' // 点设备自动切到问答
}
</script>

<template>
  <div class="layout">
    <header class="topbar">
      <span>设备知识问答 + 拓扑联动 · V0（断网可跑最小闭环）</span>
      <span class="clock">{{ clockText }}</span>
      <div class="tabs">
        <button :class="{ on: rightTab === 'sensor' }" @click="rightTab = 'sensor'">实时监测</button>
        <button :class="{ on: rightTab === 'chat' }" @click="rightTab = 'chat'">设备问答</button>
      </div>
    </header>
    <div class="body">
      <div class="left"><TopoGraph @select="onSelect" /></div>
      <div class="right">
        <SensorPanel v-show="rightTab === 'sensor'" />
        <ChatPanel v-show="rightTab === 'chat'" :device="selectedDevice" />
      </div>
    </div>
  </div>
</template>

<style>
* { box-sizing: border-box; }
html, body, #app { height: 100%; margin: 0; }
.layout { display: flex; flex-direction: column; height: 100vh; font-family: system-ui, sans-serif; }
.topbar { height: 44px; display: flex; align-items: center; padding: 0 16px; background: #1f2937; color: #fff; font-size: 14px; }
.topbar .clock { margin-left: 16px; color: #93c5fd; font-size: 13px; font-variant-numeric: tabular-nums; letter-spacing: .3px; }
.topbar .tabs { margin-left: auto; display: flex; gap: 6px; }
.topbar .tabs button { background: transparent; color: #cbd5e1; border: 1px solid #4b5563; border-radius: 5px; padding: 4px 12px; cursor: pointer; font-size: 12px; }
.topbar .tabs button.on { background: #fff; color: #1f2937; border-color: #fff; }
.body { flex: 1; display: flex; min-height: 0; }
.left { width: 60%; border-right: 1px solid #ddd; position: relative; }
.right { width: 40%; display: flex; flex-direction: column; min-height: 0; }
</style>
