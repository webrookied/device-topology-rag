# rag/store.py - sqlite-vec 向量库：建表 / 写入 / topK 查询 / 引用原文（§2 向量库选型）
import sqlite3

import sqlite_vec

from config import VECTOR_DB

DIM = 1024  # bge-large-zh-v1.5 输出维度


def get_conn():
    conn = sqlite3.connect(VECTOR_DB)
    conn.enable_load_extension(True)
    sqlite_vec.load(conn)
    conn.enable_load_extension(False)
    return conn


def init_store():
    """清空并重建向量表与元数据表（§6.4 可一键重建）。"""
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        f"CREATE VIRTUAL TABLE IF NOT EXISTS vec_chunks USING vec0(embedding float[{DIM}])"
    )
    cur.execute(
        """CREATE TABLE IF NOT EXISTS meta(
            rowid INTEGER PRIMARY KEY,
            chunk_id TEXT, doc_id TEXT, title TEXT, category TEXT,
            device_ids TEXT, section_path TEXT, text TEXT
        )"""
    )
    conn.commit()
    conn.close()


def insert_chunks(chunks, embeddings):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM vec_chunks")
    cur.execute("DELETE FROM meta")
    for i, (c, emb) in enumerate(zip(chunks, embeddings), start=1):
        blob = emb.tobytes() if hasattr(emb, "tobytes") else bytes(emb)
        cur.execute(
            "INSERT INTO vec_chunks(rowid, embedding) VALUES (?, ?)", (i, blob)
        )
        cur.execute(
            "INSERT INTO meta(rowid, chunk_id, doc_id, title, category, device_ids, section_path, text) "
            "VALUES (?,?,?,?,?,?,?,?)",
            (
                i,
                c["chunk_id"],
                c["doc_id"],
                c["title"],
                c["category"],
                ",".join(c["device_ids"]),
                c.get("section_path", ""),
                c["text"],
            ),
        )
    conn.commit()
    conn.close()


def search(query_emb, top_k=15):
    """KNN 检索，返回带元数据的 chunk 列表（distance 越小越优）。

    sqlite-vec 的 vec0 表要求 MATCH 出现在 WHERE 中并配合 k = ?，
    不能写成 ORDER BY embedding MATCH（否则报 "unable to use function MATCH"）。
    """
    conn = get_conn()
    cur = conn.cursor()
    blob = query_emb.tobytes() if hasattr(query_emb, "tobytes") else bytes(query_emb)
    rows = cur.execute(
        "SELECT rowid, distance FROM vec_chunks WHERE embedding MATCH ? AND k = ?",
        (blob, top_k),
    ).fetchall()
    out = []
    for rowid, dist in rows:
        m = cur.execute(
            "SELECT chunk_id,doc_id,title,category,device_ids,section_path,text "
            "FROM meta WHERE rowid=?",
            (rowid,),
        ).fetchone()
        out.append(
            {
                "chunk_id": m[0],
                "doc_id": m[1],
                "title": m[2],
                "category": m[3],
                "device_ids": m[4].split(",") if m[4] else [],
                "section_path": m[5],
                "text": m[6],
                "distance": dist,
            }
        )
    conn.close()
    return out


def get_doc_text(doc_id):
    """按 doc_id 取整篇文档（合并其所有 section），用于文档级召回。

    缺陷记录被切成「概况/现象/处理/结论」多段，若只召回其中一段，
    模型会看不到关键字段（如缺陷类别），因此召回时按文档聚合。
    """
    conn = get_conn()
    cur = conn.cursor()
    rows = cur.execute(
        "SELECT chunk_id,title,category,device_ids,section_path,text "
        "FROM meta WHERE doc_id=? ORDER BY rowid",
        (doc_id,),
    ).fetchall()
    conn.close()
    if not rows:
        return None
    head = rows[0]
    return {
        "chunk_id": head[0],
        "doc_id": doc_id,
        "title": head[1],
        "category": head[2],
        "device_ids": head[3].split(",") if head[3] else [],
        "section_path": head[4],
        "text": "\n".join(r[5] for r in rows),
    }


def get_chunk(chunk_id):
    """GET /api/doc/{chunk_id} 返回引用原文（§6.3）。"""
    conn = get_conn()
    cur = conn.cursor()
    m = cur.execute(
        "SELECT chunk_id,doc_id,title,category,device_ids,section_path,text "
        "FROM meta WHERE chunk_id=?",
        (chunk_id,),
    ).fetchone()
    conn.close()
    if not m:
        return None
    return {
        "chunk_id": m[0],
        "doc_id": m[1],
        "title": m[2],
        "category": m[3],
        "device_ids": m[4].split(",") if m[4] else [],
        "section_path": m[5],
        "text": m[6],
    }
