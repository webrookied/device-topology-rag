# device-topology-rag

> **设备知识问答 + 拓扑联动** — 点击拓扑图上的设备节点，右侧问答面板流式回答，每条答案带文档引用，图上高亮关联设备。**全链路断网可运行。**

个人求职作品集 V0：证明「**电力图可视化 + 内网 RAG**」复合能力，并带一套**真实 ESP32-S3 硬件节点**（温湿度采集 → HTTPS 上报 → 前端实时展示）。

---

## 一眼看架构

```
┌──────────────────────── 浏览器 (Vue 3 + TypeScript) ────────────────────────┐
│  左：G6 v5 拓扑图        │  右：问答面板（SSE 流式 + 引用卡片）             │
│  点击节点 → device_id   │  ← tokens / citations / highlight                │
└─────────────────────────┼──────────────────────────────────────────────────┘
                          │ HTTP / SSE
┌─────────────────────────┴──────────────────────────────────────────────────┐
│  FastAPI :8000                                                              │
│   GET /api/graph              → 拓扑节点/边（含设备元数据）                 │
│   POST /api/chat (SSE)        → RAG 管线流式输出                            │
│   GET /api/doc/{chunk_id}     → 引用原文片段                                │
│   GET /api/telemetry          → ESP32 上报的温湿度数据                      │
│                                                                              │
│  RAG 管线（全部手写，不用 LangChain）：                                     │
│    question + device_id → 设备上下文装配 → BGE-M3 向量化                    │
│    → sqlite-vec topK 检索 → prompt 组装 → Ollama 7B 流式生成                │
│    → citation 与 related_device_ids 回传                                     │
└────────────────────────────────────────────────────────────────────────────┘
                                    ▲ HTTPS POST
┌───────────────────────────────────┴────────────────────────────────────────┐
│  ESP32-S3-N16R8 节点（oled-test/）                                          │
│   SHT30 温湿度 (I2C) + SSD1306 OLED + WiFi → 每 30 分钟上报                 │
│   正式 PCB 工程见嘉立创EDA（ENV-S3-01）                                     │
└────────────────────────────────────────────────────────────────────────────┘
```

---

## 技术栈

| 层 | 选型 |
|---|---|
| 前端 | Vue 3 + TypeScript + Vite + Ant Design + G6 v5 + ECharts |
| 后端 | Python 3.11+ / FastAPI / sse-starlette |
| LLM | Ollama + Qwen2.5-7B-Instruct Q4（本地推理，CPU 可跑） |
| Embedding | BGE-M3 / bge-large-zh-v1.5（本地模型） |
| 向量库 | sqlite-vec（零依赖单文件） |
| 硬件 | ESP32-S3-N16R8 + SHT30 + SSD1306 OLED（PlatformIO / Arduino） |
| EDA | 嘉立创EDA专业版（EasyEDA Pro API 辅助设计 PCB） |

---

## 目录说明

| 目录 | 内容 |
|---|---|
| `v0-device-qa-topology/` | 主项目：FastAPI 后端 + Vue 前端 + RAG 管线 + 知识库数据 |
| `share-demo/` | **零安装演示页**：单文件 HTML，双击浏览器打开，断网可跑（推荐先看这个） |
| `oled-test/` | ESP32-S3 固件源码 + 硬件采购清单 + 正式 PCB 设计说明 |
| `temperature-monitor/` | 早期 DS18B20 版本（历史保留） |
| `V0-设备知识问答与拓扑联动-开发方案.md` | 完整开发蓝皮书（目标/验收/架构/选型纪律） |
| `验证操作手册.md` | 演示页与真实服务的验证步骤 |

---

## 快速开始

### 路线 A：零安装看演示（3 分钟）

双击 `share-demo/index.html`。单文件、无外部依赖、断网可用，直接可转发。

### 路线 B：跑完整项目

```bash
# 1. 准备模型（模型权重不入库，按下面的地址下载到 models/）
#    LLM:    Qwen2.5-7B-Instruct-Q4_K_M.gguf  → models/llm/
#    Embed:  BAAI/bge-large-zh-v1.5           → models/embed/

# 2. 启动后端（Ollama :8099 + FastAPI :8000）
cd v0-device-qa-topology
start.bat          # Windows

# 3. 启动前端
cd frontend
npm install
npm run dev        # http://localhost:5173
```

> 详细步骤与验收清单见 `v0-device-qa-topology/RUN.md` 和 `验证操作手册.md`。

### 硬件节点（可选）

```bash
# 1. 复制配置模板并填入你的 WiFi / 服务地址
cp oled-test/src/secrets.h.example oled-test/src/secrets.h

# 2. PlatformIO 编译烧录
pio run -d oled-test -t upload --upload-port COM4
```

前端遥测代理需要 `.env.local`：

```bash
cp v0-device-qa-topology/frontend/.env.local.example \
   v0-device-qa-topology/frontend/.env.local
# 填入 VITE_TELEMETRY_HOST 与 VITE_TELEMETRY_SHARECODE
```

---

## 验收标准

| # | 项目 | 标准 |
|---|---|---|
| 1 | 正确率 | 20 条黄金问题答对 ≥ 14 条，无引用直接判错 |
| 2 | 引用溯源 | 每条回答带文档名 + 章节定位，可点击看原文 |
| 3 | 性能 | 点击节点 → 首字 ≤ 2s，完整回答 ≤ 8s |
| 4 | 离线 | 拔网线可完整演示 |
| 5 | 可交付 | README + 演示录屏 + 一键启动脚本 |

---

## 设计纪律

1. **不用任何公司内部资料** — 语料只用公开标准（DL/T、GB）、公开设备手册、自编模拟台账。
2. **核心检索链路手写** — 切分、embedding、向量检索、引用定位均自己实现。
3. **不做 UI 美化** — 评分点是指标与引用溯源，不是样式。

---

## 状态

- [x] RAG 检索链路 + SSE 流式输出
- [x] G6 拓扑图 + 节点点击联动
- [x] 引用溯源与高亮
- [x] 零安装单文件演示页
- [x] ESP32-S3 硬件节点 + 公网遥测上报
- [x] 正式 PCB 原理图与封装布局（嘉立创EDA）
- [ ] PCB 板框 / 布线 / 丝印（EDA 界面手工完成）
- [ ] SHT30 固件适配 + 深度睡眠省电
