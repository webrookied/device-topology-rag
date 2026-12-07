# scripts/ingest.py - 语料 → 切分 → embedding → 写向量库（§6.4）
# 用法：python scripts/ingest.py
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "backend"))

from rag.chunker import chunk_corpus  # noqa: E402
from rag.embedder import encode  # noqa: E402
from rag.store import init_store, insert_chunks  # noqa: E402


def main():
    print("切分语料...")
    chunks = chunk_corpus()
    print(f"  chunks: {len(chunks)}")
    print("加载 BGE 模型并向量化（首次会预热）...")
    embeddings = encode([c["text"] for c in chunks])
    print("初始化向量库并写入...")
    init_store()
    insert_chunks(chunks, embeddings)
    cat = Counter(c["category"] for c in chunks)
    print("完成。category 分布:", dict(cat))
    print("向量库已重建，可启动后端验证检索。")


if __name__ == "__main__":
    main()
