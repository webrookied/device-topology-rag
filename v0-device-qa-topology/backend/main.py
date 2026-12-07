# main.py - FastAPI 入口，注册路由（§6）
import json
import sqlite3

import requests
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sse_starlette.sse import EventSourceResponse

from chat import chat_stream
from config import LLM_BASE_URL, VECTOR_DB
from graph import get_graph
from rag.store import get_chunk
import telemetry

app = FastAPI(title="设备知识问答 + 拓扑联动 V0")
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"]
)


@app.get("/api/graph")
def api_graph():
    """返回完整 topology.json（§6.1）。"""
    return get_graph()


@app.post("/api/chat")
async def api_chat(req: Request):
    """SSE 流式问答（§6.2）。"""
    body = await req.json()
    question = body.get("question", "")
    device_id = body.get("device_id", "")
    return EventSourceResponse(chat_stream(question, device_id))


@app.get("/api/doc/{chunk_id}")
def api_doc(chunk_id: str):
    """返回引用原文片段（§6.3）。"""
    c = get_chunk(chunk_id)
    if not c:
        return {"error": "not found"}
    return c


@app.post("/api/telemetry")
async def api_telemetry_post(req: Request):
    """接收 ESP32 上报的温湿度（§P0）。

    Body: {"device_id": "ENV-S3-01", "temp": 22.6, "hum": 74}
    校验温度 -40~85、湿度 0~100，越界视为脏数据拒绝。
    """
    body = await req.json()
    device_id = str(body.get("device_id", "")).strip()[:64]
    try:
        temp = float(body.get("temp"))
        hum = float(body.get("hum"))
    except (TypeError, ValueError):
        raise HTTPException(status_code=400, detail="temp/hum must be numbers")
    if not device_id:
        raise HTTPException(status_code=400, detail="device_id required")
    if not (-40 <= temp <= 85) or not (0 <= hum <= 100):
        raise HTTPException(status_code=400, detail="temp/hum out of range")
    return telemetry.save(device_id, temp, hum)


@app.get("/api/telemetry")
def api_telemetry_get(device_id: str = "", limit: int = 30):
    """查询最近遥测读数（§P0）。前端实时监测面板轮询此接口。"""
    limit = max(1, min(limit, 200))
    return {
        "readings": telemetry.latest(device_id or None, limit),
        "devices": telemetry.devices(),
    }


@app.get("/api/health")
def api_health():
    """一眼看全链路是否就绪：后端自身 / LLM 服务 / 向量库 / 拓扑图。

    浏览器直接打开 http://127.0.0.1:8000/api/health 即可，不用翻日志。
    LLM 探测必须绕系统代理（本机代理会拦截 localhost 请求）。
    """
    ok = True

    # 1) LLM 服务（llama.cpp server，OpenAI 兼容）
    llm = {"url": LLM_BASE_URL, "up": False, "model": None, "error": None}
    try:
        s = requests.Session()
        s.trust_env = False  # 绕开 127.0.0.1:63890 系统代理
        r = s.get(LLM_BASE_URL + "/v1/models", timeout=3)
        if r.status_code == 200:
            data = r.json().get("data") or []
            llm["up"] = True
            llm["model"] = data[0]["id"].split("/")[-1] if data else None
        else:
            llm["error"] = f"HTTP {r.status_code}"
    except Exception as e:
        llm["error"] = f"{type(e).__name__}: {e}"
    if not llm["up"]:
        ok = False

    # 2) 向量库（chunk 数 / 文档数）
    vec = {"path": VECTOR_DB, "chunks": 0, "docs": 0, "error": None}
    try:
        conn = sqlite3.connect(VECTOR_DB)
        cur = conn.cursor()
        vec["chunks"] = cur.execute("SELECT COUNT(*) FROM meta").fetchone()[0]
        vec["docs"] = cur.execute("SELECT COUNT(DISTINCT doc_id) FROM meta").fetchone()[0]
        conn.close()
    except Exception as e:
        vec["error"] = f"{type(e).__name__}: {e}"
    if vec["chunks"] == 0:
        ok = False

    # 3) 拓扑图
    graph = {"nodes": 0, "edges": 0, "error": None}
    try:
        g = get_graph()
        graph["nodes"] = len(g.get("nodes", []))
        graph["edges"] = len(g.get("edges", []))
    except Exception as e:
        graph["error"] = f"{type(e).__name__}: {e}"
    if graph["nodes"] == 0:
        ok = False

    # 4) 遥测库（只读检查，不因无数据判失败）
    tele = {"devices": 0, "rows": 0, "error": None}
    try:
        devs = telemetry.devices()
        tele["devices"] = len(devs)
        tele["rows"] = sum(d["count"] for d in devs)
    except Exception as e:
        tele["error"] = f"{type(e).__name__}: {e}"

    return {"ok": ok, "llm": llm, "vectorstore": vec, "graph": graph, "telemetry": tele}
