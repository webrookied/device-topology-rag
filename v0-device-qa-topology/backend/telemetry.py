# telemetry.py - 设备遥测上报与查询（§P0）
# ESP32-S3 温湿度数据 -> SQLite -> 前端实时监测面板
import os
import sqlite3
import time
from typing import Optional

from config import DATA_DIR

DB_PATH = os.path.join(DATA_DIR, "telemetry.sqlite")
MAX_ROWS = 5000  # 防止无限增长，超出后清理最旧数据


def _init_db() -> None:
    os.makedirs(DATA_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS telemetry (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                device_id TEXT    NOT NULL,
                temp      REAL    NOT NULL,
                hum       REAL    NOT NULL,
                ts        INTEGER NOT NULL
            )
            """
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_telemetry_device_ts "
            "ON telemetry(device_id, ts DESC)"
        )
        conn.commit()
    finally:
        conn.close()


def save(device_id: str, temp: float, hum: float) -> dict:
    """写入一条遥测记录，返回带时间戳的确认。"""
    _init_db()
    ts = int(time.time() * 1000)
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute(
            "INSERT INTO telemetry(device_id, temp, hum, ts) VALUES (?, ?, ?, ?)",
            (device_id, temp, hum, ts),
        )
        # 清理 oldest，保持库体积可控
        count = conn.execute("SELECT COUNT(*) FROM telemetry").fetchone()[0]
        if count > MAX_ROWS:
            conn.execute(
                "DELETE FROM telemetry WHERE id IN "
                "(SELECT id FROM telemetry ORDER BY id ASC LIMIT ?)",
                (count - MAX_ROWS,),
            )
        conn.commit()
    finally:
        conn.close()
    return {"ok": True, "device_id": device_id, "temp": temp, "hum": hum, "ts": ts}


def latest(device_id: Optional[str] = None, limit: int = 30) -> list:
    """查询最近 N 条；指定 device_id 时只查该设备。倒序返回（最新在前）。"""
    _init_db()
    conn = sqlite3.connect(DB_PATH)
    try:
        if device_id:
            rows = conn.execute(
                "SELECT device_id, temp, hum, ts FROM telemetry "
                "WHERE device_id = ? ORDER BY ts DESC LIMIT ?",
                (device_id, limit),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT device_id, temp, hum, ts FROM telemetry "
                "ORDER BY ts DESC LIMIT ?",
                (limit,),
            ).fetchall()
    finally:
        conn.close()
    return [
        {"device_id": r[0], "temp": r[1], "hum": r[2], "ts": r[3]}
        for r in rows
    ]


def devices() -> list:
    """返回所有上报过的设备及其最后上报时间。"""
    _init_db()
    conn = sqlite3.connect(DB_PATH)
    try:
        rows = conn.execute(
            "SELECT device_id, MAX(ts) AS last_ts, COUNT(*) AS n "
            "FROM telemetry GROUP BY device_id ORDER BY last_ts DESC"
        ).fetchall()
    finally:
        conn.close()
    return [{"device_id": r[0], "last_ts": r[1], "count": r[2]} for r in rows]
