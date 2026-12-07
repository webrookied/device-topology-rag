<script setup lang="ts">
import { ref, watch } from 'vue'
import { chatStream } from '../api'

const props = defineProps<{ device: { id: string; name: string } | null }>()
const question = ref('')
const answer = ref('')
const citations = ref<any[]>([])
const latency = ref<any>(null)
const streaming = ref(false)

function buildQ(): string {
  if (!props.device) return question.value
  const base = `${props.device.name}的基本情况和历史缺陷是什么？`
  return question.value.trim() || base
}

function renderMd(s: string): string {
  return s
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/\n/g, '<br/>')
}

async function send() {
  if (streaming.value) return
  answer.value = ''
  citations.value = []
  latency.value = null
  streaming.value = true
  await chatStream(buildQ(), props.device?.id || '', {
    onToken: (t) => (answer.value += t),
    onCitation: (c) => (citations.value = c),
    onHighlight: (ids) =>
      window.dispatchEvent(new CustomEvent('highlight', { detail: ids })),
    onDone: (m) => (latency.value = m),
    onError: (m) => (answer.value += '\n[错误] ' + m),
  })
  streaming.value = false
}

watch(
  () => props.device,
  () => {
    if (props.device) send()
  }
)
</script>

<template>
  <div class="chat">
    <div class="qbar">
      <input
        v-model="question"
        placeholder="输入问题，或点击左侧设备自动发起"
        @keyup.enter="send"
      />
      <button :disabled="streaming" @click="send">发送</button>
    </div>
    <div class="answer" v-html="renderMd(answer)"></div>
    <div v-if="citations.length" class="cites">
      <div v-for="c in citations" :key="c.chunk_id" class="cite">
        📎 《{{ c.title }}》
        <span class="snippet">{{ c.snippet }}</span>
      </div>
    </div>
    <div v-if="latency" class="lat">
      首字 {{ latency.latency_ms.first_token }}ms · 总
      {{ latency.latency_ms.total }}ms · {{ latency.model }}
    </div>
  </div>
</template>

<style scoped>
.chat { display: flex; flex-direction: column; height: 100%; padding: 10px; gap: 8px; }
.qbar { display: flex; gap: 6px; }
.qbar input { flex: 1; padding: 6px 8px; border: 1px solid #ccc; border-radius: 6px; }
.qbar button {
  padding: 6px 14px; border: none; border-radius: 6px; background: #1f2937; color: #fff; cursor: pointer;
}
.answer {
  flex: 1; overflow: auto; white-space: pre-wrap; font-size: 13px; line-height: 1.6;
  border: 1px solid #eee; border-radius: 6px; padding: 8px;
}
.cites { font-size: 12px; }
.cite { background: #f3f4f6; border-radius: 4px; padding: 4px 6px; margin-bottom: 4px; }
.snippet { color: #555; }
.lat { font-size: 12px; color: #888; }
</style>
