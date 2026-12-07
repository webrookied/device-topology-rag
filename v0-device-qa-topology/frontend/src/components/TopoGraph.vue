<script setup lang="ts">
import { onMounted, onBeforeUnmount, ref } from 'vue'
import { Graph } from '@antv/g6'
import { fetchGraph } from '../api'

const emit = defineEmits<{ (e: 'select', d: any): void }>()
let graph: Graph | null = null
const info = ref<any>(null)

const VL_COLOR: Record<string, string> = {
  '110kV': '#C02020',
  '35kV': '#E08A00',
  '10kV': '#1F7A1F',
}

function shapeFor(type: string): string {
  if (type === 'BusbarSection') return 'rect'
  if (type === 'Breaker') return 'rect'
  if (type === 'Disconnector') return 'rect'
  return 'circle'
}

function highlight(ids: string[]) {
  if (!graph) return
  const states: Record<string, string[]> = {}
  graph.getNodeData().forEach((n: any) => {
    states[n.id] = ids.includes(n.id) ? ['highlight'] : ['dim']
  })
  graph.setElementState(states)
  setTimeout(() => {
    const reset: Record<string, string[]> = {}
    graph!.getNodeData().forEach((n: any) => (reset[n.id] = []))
    graph!.setElementState(reset)
  }, 3000)
}

function onHighlightEvent(e: Event) {
  highlight((e as CustomEvent<string[]>).detail)
}

onMounted(async () => {
  const topo = await fetchGraph()
  const data = {
    nodes: topo.nodes.map((n: any) => ({ id: n.id, type: shapeFor(n.type), data: n })),
    edges: topo.edges.map((e: any) => ({ source: e.source, target: e.target })),
  }
  graph = new Graph({
    container: document.getElementById('topo') as HTMLElement,
    data,
    autoFit: 'view',
    node: {
      style: {
        fill: (d: any) => VL_COLOR[d.data.voltageLevel] || '#666',
        labelText: (d: any) => d.data.name,
        size: 18,
        lineWidth: 1,
      },
      state: {
        selected: { stroke: '#000', lineWidth: 3 },
        highlight: { stroke: '#ffeb3b', lineWidth: 3, opacity: 1 },
        dim: { opacity: 0.3 },
      },
    },
    edge: { style: { stroke: '#bbb', lineWidth: 1 } },
    layout: { type: 'antv-dagre', rankdir: 'TB', nodesep: 8, ranksep: 30 },
    behaviors: ['drag-canvas', 'zoom-canvas', 'drag-element'],
  })
  await graph.render()
  graph.on('node:click', (e: any) => {
    const id = e.target?.id ?? e.itemId
    const node = topo.nodes.find((n: any) => n.id === id)
    info.value = node
    emit('select', node)
  })
  window.addEventListener('highlight', onHighlightEvent)
})

onBeforeUnmount(() => {
  window.removeEventListener('highlight', onHighlightEvent)
  graph?.destroy()
})
</script>

<template>
  <div class="topo-wrap">
    <div id="topo" class="topo"></div>
    <div v-if="info" class="info">
      <div><b>{{ info.name }}</b> ({{ info.id }})</div>
      <div>类型：{{ info.type }} · 电压：{{ info.voltageLevel }}</div>
      <div v-for="(v, k) in info.attrs" :key="k" class="attr">{{ k }}：{{ v }}</div>
    </div>
  </div>
</template>

<style scoped>
.topo-wrap { position: relative; width: 100%; height: 100%; }
.topo { width: 100%; height: 100%; }
.info {
  position: absolute; top: 8px; left: 8px; background: rgba(255, 255, 255, 0.95);
  border: 1px solid #ddd; border-radius: 6px; padding: 8px 10px; font-size: 12px; max-width: 260px;
}
.attr { color: #555; }
</style>
