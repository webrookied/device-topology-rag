# scripts/download_models.py
# 用 huggingface_hub 的 Python API 拉取本地模型，避免 CLI 模块路径问题。
# 用法（在 backend/.venv 中运行）：
#   HF_ENDPOINT=https://hf-mirror.com python scripts/download_models.py
import os

from huggingface_hub import hf_hub_download, snapshot_download

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LLM_DIR = os.path.join(BASE, "models", "llm")
EMBED_DIR = os.path.join(BASE, "models", "embed", "BAAI", "bge-large-zh-v1.5")

os.makedirs(LLM_DIR, exist_ok=True)
os.makedirs(EMBED_DIR, exist_ok=True)

print("== [1/2] Qwen2.5-3B-Instruct-GGUF (q4_k_m) ==")
gguf_path = hf_hub_download(
    repo_id="Qwen/Qwen2.5-3B-Instruct-GGUF",
    filename="qwen2.5-3b-instruct-q4_k_m.gguf",
    local_dir=LLM_DIR,
    local_dir_use_symlinks=False,
)
print("GGUF ->", gguf_path)

print("== [2/2] BAAI/bge-large-zh-v1.5 ==")
bge_path = snapshot_download(
    repo_id="BAAI/bge-large-zh-v1.5",
    local_dir=EMBED_DIR,
    local_dir_use_symlinks=False,
)
print("BGE  ->", bge_path)

print("ALL DONE")
