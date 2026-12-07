# chat.py - /api/chat SSE 管线 ①-⑤（§3 / §6.2）
import json
import time

import requests

from config import LLM_CHAT_URL, LLM_MODEL
from graph import build_device_context
from rag.prompts import build_messages
from rag.retriever import retrieve

# 本机直连：绕开系统代理（否则 127.0.0.1 请求会被代理拦截，断网时尤其致命）
_SESSION = requests.Session()
_SESSION.trust_env = False


def _gen(question, device_id):
    t0 = time.time()
    # ① 设备上下文装配
    device_context = build_device_context(device_id) if device_id else "（未指定设备）"
    # ② 向量检索
    chunks = retrieve(question, device_id)
    # 检索可观测：把「问什么、召回哪几篇」写进日志，排查答非所问时先看这一行
    print(
        f"[RAG] q={question[:40]!r} device={device_id or '-'} -> {len(chunks)} docs: "
        + " | ".join(f"{c['doc_id']}:{c['title']}" for c in chunks),
        flush=True,
    )
    # ③ messages 组装（chat 模板，模型以助手身份作答，不复述资料）
    messages = build_messages(question, device_context, chunks)
    # 关联设备（用于 ⑤ 高亮）
    related = []
    for c in chunks:
        related += c.get("device_ids", [])
    related = list(dict.fromkeys(related))

    # ④ llama.cpp 流式生成（OpenAI 兼容 /v1/chat/completions）→ SSE 逐 token 推送
    first_token = None
    try:
        with _SESSION.post(
            LLM_CHAT_URL,
            json={"model": LLM_MODEL, "messages": messages, "stream": True, "temperature": 0.1, "max_tokens": 256},
            stream=True,
            timeout=180,
        ) as r:
            for line in r.iter_lines():
                if not line:
                    continue
                if line.startswith(b"data:"):
                    line = line[5:].strip()
                if not line:
                    continue
                if line == b"[DONE]":
                    break
                try:
                    obj = json.loads(line)
                except Exception:
                    continue
                choices = obj.get("choices") or []
                if not choices:
                    continue
                delta = choices[0].get("delta") or {}
                content = delta.get("content", "")
                if content:
                    if first_token is None:
                        first_token = time.time()
                    yield {
                        "event": "token",
                        "data": json.dumps({"text": content}, ensure_ascii=False),
                    }
                if choices[0].get("finish_reason") is not None:
                    break
    except Exception as e:  # noqa: BLE001
        yield {
            "event": "error",
            "data": json.dumps({"message": str(e)}, ensure_ascii=False),
        }
        return

    # ⑤ 引用卡片与高亮
    citations = [
        {
            "chunk_id": c["chunk_id"],
            "doc_id": c["doc_id"],
            "title": c["title"],
            "section": c.get("section_path", ""),
            "snippet": c["text"][:120],
        }
        for c in chunks
    ]
    yield {
        "event": "citation",
        "data": json.dumps({"chunks": citations}, ensure_ascii=False),
    }
    yield {
        "event": "highlight",
        "data": json.dumps({"device_ids": related}, ensure_ascii=False),
    }
    ft = int((first_token - t0) * 1000) if first_token else -1
    tot = int((time.time() - t0) * 1000)
    print(f"[LLM] first_token={ft}ms total={tot}ms cites={len(citations)}", flush=True)
    yield {
        "event": "done",
        "data": json.dumps(
            {"latency_ms": {"first_token": ft, "total": tot}, "model": LLM_MODEL},
            ensure_ascii=False,
        ),
    }


async def chat_stream(question, device_id):
    """sse-starlette 需要异步生成器，内部委托同步管线。"""
    for item in _gen(question, device_id):
        yield item
