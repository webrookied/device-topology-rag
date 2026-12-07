# 运行手册 · 后端启动与日志查看

> 结论先说：**后端现在就已经跑起来了**，浏览器打开这两个地址就能确认：
> - <http://127.0.0.1:8000/api/health> —— 全链路状态（一行 JSON 看三服务死没死）
> - <http://127.0.0.1:8000/docs> —— Swagger UI，四个接口可以点着试
>
> 想看日志、想自己重启，看下面几节。

---

## 一、三个服务在哪

| 服务 | 地址 | 进程 | 日志文件（绝对路径） |
|---|---|---|---|
| **LLM 服务**（llama.cpp） | http://127.0.0.1:8099 | `python -m llama_cpp.server` | `D:\设备知识问答 + 拓扑联动\v0-device-qa-topology\llm_server.log` |
| **后端 API**（FastAPI） | http://127.0.0.1:8000 | `python -m uvicorn main:app` | `D:\设备知识问答 + 拓扑联动\v0-device-qa-topology\backend_server.log` |
| **前端**（Vite） | http://localhost:5173 | `npm run dev` | `D:\设备知识问答 + 拓扑联动\v0-device-qa-topology\vite_dev.log` |

调用顺序：**浏览器 5173 → 后端 8000 → LLM 8099 → 磁盘上的 GGUF 模型**。
后端挂了，前端只会转圈；LLM 挂了，后端 `/api/chat` 会立刻回一个 `event: error`。

---

## 二、把后端跑起来（三种方式，任选）

### 方式 A：一键 `start.bat`（最省事）

双击 `v0-device-qa-topology\start.bat`，会自动弹两个窗口（LLM + 后端）。
窗口 **不要关**，日志就实时打在窗口里。前端再开一个终端：

```bat
cd frontend
npm run dev
```

### 方式 B：三个终端手动起（推荐，日志最直观）

```bat
cd /d "D:\设备知识问答 + 拓扑联动\v0-device-qa-topology"

set VENV=backend\.venv\Scripts\python.exe
set HF_HUB_OFFLINE=1
set OPENBLAS_NUM_THREADS=1
set OMP_NUM_THREADS=1
set MKL_NUM_THREADS=1

:: 终端 1 —— LLM 服务（:8099）
%VENV% -m llama_cpp.server --model models\llm\qwen2.5-3b-instruct-q4_k_m.gguf ^
  --host 127.0.0.1 --port 8099 --n_ctx 2048 --n_batch 256 --logits_all False

:: 终端 2 —— 后端（:8000）
%VENV% -m uvicorn main:app --app-dir backend --host 127.0.0.1 --port 8000

:: 终端 3 —— 前端（:5173）
cd frontend && npm run dev
```

> `--logits_all False` 不能省，否则会分配 `n_ctx × 151936 × 4B` 的大数组，直接 MemoryError。
> 内存吃紧时降配：`--n_ctx 1024 --n_batch 128` + 换 `q3_k_m` 模型。

### 方式 C：后台静默 + 全部落日志（当前电脑就是这个状态）

`start.bat` 会弹两个可见窗口；如果不想看窗口、只要日志文件，用 `start /b`：

```bat
cd /d "D:\设备知识问答 + 拓扑联动\v0-device-qa-topology"
set HF_HUB_OFFLINE=1
set OPENBLAS_NUM_THREADS=1
set OMP_NUM_THREADS=1

rem 后端
start /b "" backend\.venv\Scripts\python.exe -m uvicorn main:app --app-dir backend --host 127.0.0.1 --port 8000 > backend_server.log 2>&1

rem 前端
start /b "" cmd /c "cd frontend && npm run dev > ..\vite_dev.log 2>&1"

rem LLM
start /b "" backend\.venv\Scripts\python.exe -m llama_cpp.server --model models\llm\qwen2.5-3b-instruct-q4_k_m.gguf --host 127.0.0.1 --port 8099 --n_ctx 2048 --n_batch 256 --logits_all False > llm_server.log 2>&1
```

> `start /b` 起的进程挂在当前 cmd 窗口上，**窗口别关**（最小化可以），关了服务一起停。
> 想让日志文件保持干净，就每次重启前确认没有残留进程占着 8000/8099。

---

## 二·补、后端有哪些接口（可直接调）

FastAPI 自带 Swagger：打开 <http://127.0.0.1:8000/docs> 就能看到下面四个接口并直接 `Try it out`。

| 方法 | 路径 | 作用 | 命令行验证 |
|---|---|---|---|
| GET | `/api/health` | 全链路健康检查 | `curl --noproxy "*" http://127.0.0.1:8000/api/health` |
| GET | `/api/graph` | 完整拓扑（218 节点 / 221 边） | `curl --noproxy "*" http://127.0.0.1:8000/api/graph` |
| POST | `/api/chat` | SSE 流式问答（token/citation/highlight/done） | 见下 |
| GET | `/api/doc/{chunk_id}` | 取引用原文片段 | `curl --noproxy "*" http://127.0.0.1:8000/api/doc/<chunk_id>` |

命令行测问答（Git Bash / cmd 均可，`--noproxy "*"` 必须加，否则被本机代理拦）：

```bash
curl --noproxy "*" -N -X POST http://127.0.0.1:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"question":"1号主变油温过高如何处理","device_id":"T-110-01"}'
```

正常输出四段事件：

```text
event: token      data: {"text":"..."}          ← 逐字返回
event: citation   data: {"chunks":[...]}        ← 引用卡片
event: highlight  data: {"device_ids":[...]}    ← 拓扑要高亮的设备
event: done       data: {"latency_ms":{"first_token":9253,"total":11091},"model":"qwen2.5:3b-q4"}
```

> Swagger 页面上点 `/api/chat` 的 Try it out 也能跑，但浏览器会一次性显示整段 SSE，不如看 `curl -N` 直观。

---

## 三、日志怎么看（四种入口，从快到慢）

### ① 浏览器：一眼确认全链路活着（不用翻日志）

打开 <http://127.0.0.1:8000/api/health>，当前实测返回：

```json
{
  "ok": true,
  "llm": { "url": "http://127.0.0.1:8099", "up": true,
           "model": "qwen2.5-3b-instruct-q4_k_m.gguf", "error": null },
  "vectorstore": { "chunks": 144, "docs": 42, "error": null },
  "graph": { "nodes": 218, "edges": 221, "error": null }
}
```

`ok: true` = 模型加载了、向量库有数据、拓扑图读到了。
哪一项 `false` 或 `error` 有值，就是那一层出问题，直接去看对应日志。

### ② `logs.bat`：一键开实时跟随窗口

```
logs.bat            三个日志各开一个窗口，实时跟随（尾部 40 行起）
logs.bat backend    只看后端 :8000
logs.bat llm        只看 LLM :8099
logs.bat vite       只看前端 :5173
logs.bat tail       不开窗口，只打印一次的尾部内容
```

### ③ 命令行直接跟（PowerShell / Git Bash 都行）

```powershell
# PowerShell（实时跟随，Ctrl+C 退出）
Get-Content "D:\设备知识问答 + 拓扑联动\v0-device-qa-topology\backend_server.log" -Tail 50 -Wait

# Git Bash
tail -f "D:/设备知识问答 + 拓扑联动/v0-device-qa-topology/backend_server.log"

# 只看问答链路的两行关键日志
Select-String -Path backend_server.log -Pattern "^\[RAG\]|^\[LLM\]" | Select-Object -Last 10
```

### ④ 用编辑器打开（VS Code / 记事本）

文件就在项目根目录，改完代码不用切来切去：

- `backend_server.log` — 每次请求一行，几百字节一次
- `llm_server.log` — **很吵**，每次生成会追加十几行 `llama_perf_*` 统计
- `vite_dev.log` — 只有启动和热更新信息

---

## 四、后端日志里现在能看到什么

已经加了检索可观测埋点，每次提问固定输出两行：

```text
[RAG] q='1号主变高压侧断路器额定电流是多少' device=D-BRK-001 -> 4 docs: rule-005:断路器机械特性 | ledger-T-110-01:1号主变压器台账 | rule-009:有载分接开关维护 | ledger-CB-110-001:110kV第1间隔断路器台账
[LLM] first_token=23339ms total=25853ms cites=4     <- 进程刚起的第一问（要加载 BGE）
[LLM] first_token=9253ms total=11091ms cites=4      <- 热态正常水平
```

- **`[RAG]` 那行是最重要的**：答非所问时先看它 —— 召回的文档对不上，就是检索问题；召回对了还答错，才是模型问题。
- **`[LLM]` 那行**给出首字延迟 / 总耗时 / 引用条数，卡性能时看它。
- 每个 token 的分级统计在 `llm_server.log` 的 `llama_perf_context_print:` 行里，`prompt eval` ≈ 检索上下文长度，`eval` ≈ 生成速度（本机约 15–17 tokens/s）。

### 三种「慢」要分清（实测）

| 场景 | 首字延迟 | 说明 |
|---|---|---|
| **冷启动第一问** | ≈ 23.6s | 后端进程刚起，第一次检索要加载 BGE embedding 模型（391 个权重） |
| **热态**（问第二句起） | ≈ 9.3s | 纯 CPU 生成的正常水平，总耗时 ≈ 11.1s |
| 模型进程重启后首问 | ≈ 24s | GGUF 要重新读进内存（约 2GB） |

日志里看到 `Loading weights: 100%|██████████| 391/391` 这一行，就说明 BGE 刚被加载，这次慢是正常的，下一次就快了。

> 想让 `llm_server.log` 清爽些：启动参数加 `--verbose False`，会去掉绝大部分 perf 输出。

---

## 五、故障速查表

| 症状 | 先看日志哪行 | 原因 | 处理 |
|---|---|---|---|
| 页面转圈，无任何 token | `backend_server.log` 有无 `POST /api/chat` | 后端没起，或前端 proxy 指错 | 起后端；确认 `vite.config.ts` proxy 指向 `127.0.0.1:8000` |
| 返回 `event: error` | 错误信息里有 `Connection refused` | LLM 服务没起 | 起 8099，`/api/health` 里 `llm.up` 应为 true |
| `401` / `502` / 请求超时但服务明明活着 | — | **系统代理 127.0.0.1:63890 拦截了 localhost** | 代码里已 `trust_env=False`；命令行测试加 `curl --noproxy '*'` |
| 启动就 `MemoryError: unable to allocate` | 报错带 `n_ctx, 151936` | 漏了 `--logits_all False` | 补上该参数 |
| `Failed to create llama_context` | `llama_new_context_with_model` 失败 | 物理内存不够（KV cache 分配不出来） | 关掉 IDE / 微信等占内存程序，或降 `--n_ctx 1024` |
| `[Errno 10048] address already in use` | 端口号 | 8080/8081 被本机 java 服务与内部网关占用 | 本方案用 8099，别再改回 8080 |
| 前端能起但一个 token 都收不到 | 浏览器 Network 里 SSE 响应有内容 | SSE 分隔符是 `\r\n\r\n` 不是 `\n\n` | 已在 `src/api.ts` 用 `/\r?\n\r?\n/` 修复 |
| 浏览器打不开 `127.0.0.1:5173` | `vite_dev.log` 显示 `[::1]:5173` | Vite 只监听了 IPv6 | 用 `http://localhost:5173` |
| 问句能答但答错 / 答非所问 | `[RAG]` 召回列表 | 召回文档不对 | 见下一节重建向量库 |

---

## 六、停服务 / 重启

```powershell
# 看谁占着端口
Get-NetTCPConnection -LocalPort 8000,8099,5173 -State Listen |
  Select-Object LocalPort, OwningProcess

# 按端口停（示例：停后端）
Stop-Process -Id (Get-NetTCPConnection -LocalPort 8000 -State Listen).OwningProcess -Force
```

日志文件是启动时用 `>` 覆盖写入的，**重启即自动清空**，不用手动删。

---

## 七、重建数据 / 跑评测

```bat
cd /d "D:\设备知识问答 + 拓扑联动\v0-device-qa-topology"

:: 语料 → 切分 → BGE 向量化 → 写 sqlite-vec（144 chunks / 42 docs）
backend\.venv\Scripts\python.exe scripts\ingest.py

:: 20 条黄金集评测（需 LLM 服务在线），结果写 backend\eval\eval_report.md
backend\.venv\Scripts\python.exe backend\eval\run_eval.py
```

当前评测成绩：**18/20 = 90.0%**，引用命中 20/20 = 100%，平均延迟 10.94s / P95 26.11s。

---

## 八、还差的两件事（已知未完成）

1. **延迟硬指标未达标**：方案要求首字 ≤2s、完整 ≤8s，纯 CPU 实测热态首字 9.35s / 完整 11.2s。
   需要 GPU 卸载（`--n_gpu_layers`）或换更小模型（q2 量化），不是配置能解决的。
2. **断网录屏 + 浏览器目视确认 G6 高亮**：需要人在场操作，尚未完成。
