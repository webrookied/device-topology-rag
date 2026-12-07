# backend/eval/run_eval.py - 离线评估（§6.5）
# 用法：python backend/eval/run_eval.py  （需 llama.cpp server 已启动，见 config.LLM_BASE_URL）
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import requests  # noqa: E402

from config import LLM_CHAT_URL, LLM_MODEL  # noqa: E402
from graph import build_device_context  # noqa: E402
from rag.prompts import build_messages  # noqa: E402
from rag.retriever import retrieve  # noqa: E402

# 本机直连，绕开系统代理
_SESSION = requests.Session()
_SESSION.trust_env = False

GOLDEN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "golden.jsonl")
REPORT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "eval_report.md")


def ask(question, device_id):
    device_context = build_device_context(device_id) if device_id else ""
    chunks = retrieve(question, device_id) if device_id else retrieve(question, None)
    messages = build_messages(question, device_context, chunks)
    ans = ""
    try:
        r = _SESSION.post(
            LLM_CHAT_URL,
            json={"model": LLM_MODEL, "messages": messages, "stream": False, "temperature": 0.1, "max_tokens": 256},
            timeout=180,
        )
        _d = r.json()
        choices = _d.get("choices") or []
        ans = choices[0].get("message", {}).get("content", "") if choices else ""
    except Exception as e:  # noqa: BLE001
        ans = f"[ERROR] {e}"
    cited = [c["doc_id"] for c in chunks]
    return ans, cited


def main():
    rows = [json.loads(l) for l in open(GOLDEN, encoding="utf-8") if l.strip()]
    correct = cited_ok = 0
    lat = []
    lines = []
    for g in rows:
        t0 = time.time()
        ans, cited = ask(g["question"], g["device_id"])
        dt = time.time() - t0
        lat.append(dt)
        ok_kw = all(k in ans for k in g["expect_keywords"])
        ok_doc = g["expect_doc"] in cited
        hit = ok_kw and ok_doc
        correct += 1 if hit else 0
        cited_ok += 1 if ok_doc else 0
        lines.append(f"[{'OK' if hit else 'XX'}] {g['qid']} kw={ok_kw} doc={ok_doc}")

    n = len(rows)
    rep = (
        f"# Eval Report\n\n"
        f"总数: {n}\n"
        f"正确率: {correct}/{n} = {correct / n * 100:.1f}%\n"
        f"引用命中率: {cited_ok}/{n} = {cited_ok / n * 100:.1f}%\n"
        f"平均延迟: {sum(lat) / n:.2f}s / P95: {sorted(lat)[int(n * 0.95)] if n else 0:.2f}s\n\n"
        + "\n".join(lines)
    )
    with open(REPORT, "w", encoding="utf-8") as f:
        f.write(rep)
    print(rep)


if __name__ == "__main__":
    main()
