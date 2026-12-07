# rag/retriever.py - 检索 + metadata 过滤 + 引用组装（§6.2）
from config import DEVICE_EMBED_WEIGHT, TOP_K

from rag.embedder import encode
from rag.store import get_doc_text, search


def retrieve(question, device_id=None):
    """向量召回 → 设备加权 → 按文档去重取 TOP_K 篇 → 每篇返回完整正文。

    缺陷记录被切成多个 section，按 chunk 召回会只拿到其中一段（丢失关键字段）。
    因此在文档级做聚合：命中的文档返回其全部 section。
    """
    q_emb = encode([question])[0]
    # 多取候选，保证按文档去重后仍有足够数量
    hits = search(q_emb, top_k=TOP_K * 6)

    scored = []
    for h in hits:
        score = h["distance"]
        # 命中请求设备的 chunk 权重 ×1.5（distance 越小越优，故除以权重）
        if device_id and device_id in h["device_ids"]:
            score = score / DEVICE_EMBED_WEIGHT
        scored.append((score, h))
    scored.sort(key=lambda x: x[0])

    # 按 doc_id 去重，取 TOP_K 篇文档
    doc_ids = []
    for _, h in scored:
        if h["doc_id"] not in doc_ids:
            doc_ids.append(h["doc_id"])
        if len(doc_ids) >= TOP_K:
            break

    docs = []
    for did in doc_ids:
        d = get_doc_text(did)
        if d:
            docs.append(d)
    return docs
