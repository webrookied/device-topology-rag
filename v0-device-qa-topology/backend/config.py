# config.py - 路径与模型常量（§2 技术栈选型即纪律，不要替换）
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
GRAPH_PATH = os.path.join(DATA_DIR, "graph", "topology.json")
CORPUS_DIR = os.path.join(DATA_DIR, "corpus")
VECTOR_DB = os.path.join(DATA_DIR, "vectorstore.sqlite")
MODELS_DIR = os.path.join(BASE_DIR, "models")
EMBED_DIR = os.path.join(MODELS_DIR, "embed")

# LLM：llama.cpp 本地服务（免安装，断网可跑；内核与 Ollama 同为 llama.cpp）
# 用 llama-cpp-python 的 server 暴露 OpenAI 兼容接口；走 /v1/chat/completions 应用 Qwen chat 模板
# 端口 8099：8080/8081 已被本机其他服务占用。
# 启动须带 --logits_all False（否则分配 n_ctx×vocab 巨数组，内存爆），n_ctx 视可用内存调 1024~2048。
LLM_MODEL = os.environ.get("LLM_MODEL", "qwen2.5:3b-q4")
LLM_BASE_URL = os.environ.get("LLM_BASE_URL", "http://127.0.0.1:8099")
LLM_CHAT_URL = os.environ.get("LLM_CHAT_URL", LLM_BASE_URL + "/v1/chat/completions")

# Embedding：BGE 本地模型（中文检索稳定，可离线）
EMBED_MODEL = os.environ.get("EMBED_MODEL", "BAAI/bge-large-zh-v1.5")

# 检索参数
TOP_K = 4                  # 合计召回数（n_ctx=2048，4 条够用且不挤占生成空间）
DEVICE_EMBED_WEIGHT = 1.5  # 命中设备本体的 chunk 权重（§6.2 检索过滤）
