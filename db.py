import sqlite3
from datetime import datetime, timedelta
from config import DB_PATH


def _conectar():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS leituras (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            temperatura REAL    NOT NULL,
            alerta      INTEGER NOT NULL,
            timestamp   TEXT    NOT NULL
        )
    """)
    conn.commit()
    return conn


def salvar_leitura(temperatura: float, alerta: bool, timestamp: str):
    conn = _conectar()
    conn.execute(
        "INSERT INTO leituras (temperatura, alerta, timestamp) VALUES (?, ?, ?)",
        (temperatura, int(alerta), timestamp)
    )
    conn.commit()
    conn.close()


def buscar_historico(horas: int = 24) -> list[dict]:
    conn  = _conectar()
    desde = (datetime.now() - timedelta(hours=horas)).isoformat()
    rows  = conn.execute(
        "SELECT temperatura, alerta, timestamp FROM leituras "
        "WHERE timestamp >= ? ORDER BY timestamp ASC",
        (desde,)
    ).fetchall()
    conn.close()
    return [{"temperatura": r[0], "alerta": bool(r[1]), "timestamp": r[2]} for r in rows]
