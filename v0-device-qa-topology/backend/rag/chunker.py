# rag/chunker.py - 文档切分（按 Markdown 标题层级 + 滑窗）（§5.2 切分规则）
import os
import re

from config import CORPUS_DIR

FM_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)


def parse_front_matter(text):
    """解析 YAML front matter，返回 (meta, body, device_ids)。"""
    meta = {}
    body = text
    dids = []
    m = FM_RE.match(text)
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        body = text[m.end():]
    if "device_ids" in meta:
        dids = re.findall(r'"([^"]+)"', meta["device_ids"])
    return meta, body, dids


def split_by_heading(body, max_chars=500, overlap=0.15):
    """先按 #/##/### 标题分段，超长段再按字符滑窗切（重叠 15%）。"""
    sections = []
    buf = []
    for ln in body.splitlines():
        if re.match(r"^#{1,3}\s", ln):
            if buf:
                sections.append("\n".join(buf).strip())
                buf = [ln]
            else:
                buf = [ln]
        else:
            buf.append(ln)
    if buf:
        sections.append("\n".join(buf).strip())

    out = []
    for sec in sections:
        if len(sec) <= max_chars:
            out.append(sec)
        else:
            step = max(1, int(max_chars * (1 - overlap)))
            for i in range(0, len(sec), step):
                piece = sec[i : i + max_chars].strip()
                if piece:
                    out.append(piece)
    return out


def chunk_corpus():
    """遍历 corpus 目录，返回 chunk 列表（schema 见 §5.2）。"""
    results = []
    cid = 0
    for fn in sorted(os.listdir(CORPUS_DIR)):
        if not fn.endswith(".md"):
            continue
        with open(os.path.join(CORPUS_DIR, fn), "r", encoding="utf-8") as f:
            text = f.read()
        meta, body, dids = parse_front_matter(text)
        for sec in split_by_heading(body):
            if not sec.strip():
                continue
            cid += 1
            results.append(
                {
                    "chunk_id": f"c-{cid:03d}",
                    "doc_id": meta.get("doc_id", fn.replace(".md", "")),
                    "title": meta.get("title", fn),
                    "category": meta.get("category", ""),
                    "device_ids": dids,
                    "section_path": "",
                    "text": sec,
                }
            )
    return results
