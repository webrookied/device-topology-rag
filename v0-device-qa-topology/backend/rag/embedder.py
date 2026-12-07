# rag/embedder.py - BGE 加载与向量化（启动时预热，§2 Embedding 选型）
import os

from config import EMBED_DIR, EMBED_MODEL

_model = None


def load_model():
    global _model
    if _model is None:
        # 懒加载：避免未安装 sentence-transformers 时阻塞后端启动
        from sentence_transformers import SentenceTransformer

        # 优先 models/embed 本地目录，否则走 HuggingFace 缓存
        local_dir = os.path.join(EMBED_DIR, EMBED_MODEL)
        name = local_dir if os.path.isdir(local_dir) else EMBED_MODEL
        _model = SentenceTransformer(name)
    return _model


def encode(texts):
    """返回 numpy 数组（normalize 后用余弦距离）。单条或多条。"""
    m = load_model()
    if isinstance(texts, str):
        texts = [texts]
    return m.encode(texts, normalize_embeddings=True)
