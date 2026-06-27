"""
models.py — Repositorio de Gastos (CRUD)
"""
import sqlite3
from typing import Optional


class GastoRepository:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def create(self, descripcion: str, monto: float,
               categoria: str, fecha: str) -> dict:
        cur = self.conn.execute(
            """INSERT INTO gastos (descripcion, monto, categoria, fecha)
               VALUES (?, ?, ?, ?)""",
            (descripcion, round(monto, 2), categoria, fecha),
        )
        self.conn.commit()
        return self.get_by_id(cur.lastrowid)

    def list_all(self, categoria: Optional[str] = None,
                 mes: Optional[str] = None) -> list:
        query = "SELECT * FROM gastos WHERE 1=1"
        params = []
        if categoria:
            query += " AND LOWER(categoria) = LOWER(?)"
            params.append(categoria)
        if mes:                              # formato: YYYY-MM
            query += " AND strftime('%Y-%m', fecha) = ?"
            params.append(mes)
        query += " ORDER BY fecha DESC, id DESC"
        rows = self.conn.execute(query, params).fetchall()
        return [dict(r) for r in rows]

    def get_by_id(self, gasto_id: int) -> Optional[dict]:
        row = self.conn.execute(
            "SELECT * FROM gastos WHERE id = ?", (gasto_id,)
        ).fetchone()
        return dict(row) if row else None

    def update(self, gasto_id: int, descripcion: Optional[str] = None,
               monto: Optional[float] = None, categoria: Optional[str] = None,
               fecha: Optional[str] = None) -> dict:
        g = self.get_by_id(gasto_id)
        self.conn.execute(
            """UPDATE gastos
               SET descripcion=?, monto=?, categoria=?, fecha=?
               WHERE id=?""",
            (
                descripcion.strip() if descripcion else g["descripcion"],
                round(float(monto), 2) if monto is not None else g["monto"],
                categoria.strip() if categoria else g["categoria"],
                fecha if fecha else g["fecha"],
                gasto_id,
            ),
        )
        self.conn.commit()
        return self.get_by_id(gasto_id)

    def delete(self, gasto_id: int) -> None:
        self.conn.execute("DELETE FROM gastos WHERE id = ?", (gasto_id,))
        self.conn.commit()

    def estadisticas(self) -> dict:
        total = self.conn.execute(
            "SELECT COALESCE(SUM(monto), 0) FROM gastos"
        ).fetchone()[0]

        por_categoria = self.conn.execute(
            """SELECT categoria,
                      ROUND(SUM(monto), 2)  AS total,
                      COUNT(*)              AS num_gastos
               FROM gastos
               GROUP BY LOWER(categoria)
               ORDER BY total DESC"""
        ).fetchall()

        por_mes = self.conn.execute(
            """SELECT strftime('%Y-%m', fecha) AS mes,
                      ROUND(SUM(monto), 2)     AS total,
                      COUNT(*)                 AS num_gastos
               FROM gastos
               GROUP BY mes
               ORDER BY mes DESC"""
        ).fetchall()

        mayor_gasto = self.conn.execute(
            "SELECT * FROM gastos ORDER BY monto DESC LIMIT 1"
        ).fetchone()

        return {
            "total_gastado": round(total, 2),
            "num_registros": self.conn.execute(
                "SELECT COUNT(*) FROM gastos"
            ).fetchone()[0],
            "por_categoria": [dict(r) for r in por_categoria],
            "por_mes": [dict(r) for r in por_mes],
            "mayor_gasto": dict(mayor_gasto) if mayor_gasto else None,
        }
