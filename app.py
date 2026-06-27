"""
Expense Tracker API — Flask + SQLite
=====================================
CRUD de gastos personales con estadisticas y filtros por categoria/mes.

Autor: Gabriel Valderrama
GitHub: github.com/sssexpistols

Endpoints:
    GET    /                       — info de la API
    GET    /health                 — estado del servidor
    GET    /gastos                 — listar gastos (?categoria= &mes=YYYY-MM)
    POST   /gastos                 — registrar gasto
    GET    /gastos/<id>            — obtener gasto por ID
    PUT    /gastos/<id>            — actualizar gasto
    DELETE /gastos/<id>            — eliminar gasto
    GET    /estadisticas           — resumen: total, por categoria y por mes
    POST   /gastos/importar-csv    — importar gastos desde CSV
"""

import csv
import io
from flask import Flask, request, jsonify
from database import init_db, get_db
from models import GastoRepository

app = Flask(__name__)
CATEGORIAS_VALIDAS = {
    "alimentacion", "transporte", "educacion",
    "entretenimiento", "salud", "servicios", "ropa", "general"
}


# ── Helpers ───────────────────────────────────────────────────────────────────
def ok(data, status: int = 200):
    return jsonify({"ok": True, "data": data}), status


def err(message: str, status: int = 400):
    return jsonify({"ok": False, "error": message}), status


# ── Info y salud ──────────────────────────────────────────────────────────────
@app.get("/")
def index():
    return ok({
        "nombre": "Expense Tracker API",
        "version": "1.0.0",
        "autor": "Gabriel Valderrama",
        "github": "github.com/sssexpistols",
        "endpoints": [
            "GET  /gastos",
            "POST /gastos",
            "GET  /gastos/<id>",
            "PUT  /gastos/<id>",
            "DELETE /gastos/<id>",
            "GET  /estadisticas",
            "POST /gastos/importar-csv",
            "GET  /health",
        ],
    })


@app.get("/health")
def health():
    db = get_db()
    count = db.execute("SELECT COUNT(*) FROM gastos").fetchone()[0]
    return ok({"status": "ok", "registros_en_db": count})


# ── CRUD Gastos ───────────────────────────────────────────────────────────────
@app.get("/gastos")
def listar():
    db = get_db()
    categoria = request.args.get("categoria")
    mes = request.args.get("mes")        # formato: YYYY-MM
    gastos = GastoRepository(db).list_all(categoria=categoria, mes=mes)
    return ok({"total": len(gastos), "gastos": gastos})


@app.post("/gastos")
def crear():
    body = request.get_json(silent=True)
    if not body:
        return err("El cuerpo debe ser JSON.")

    descripcion = (body.get("descripcion") or "").strip()
    monto = body.get("monto")
    categoria = (body.get("categoria") or "general").strip().lower()
    fecha = (body.get("fecha") or "").strip()

    if not descripcion:
        return err("El campo 'descripcion' es obligatorio.")
    if monto is None:
        return err("El campo 'monto' es obligatorio.")
    try:
        monto = float(monto)
        if monto <= 0:
            raise ValueError
    except (ValueError, TypeError):
        return err("'monto' debe ser un número mayor a 0.")
    if categoria not in CATEGORIAS_VALIDAS:
        return err(f"Categoria invalida. Opciones: {sorted(CATEGORIAS_VALIDAS)}")
    if not fecha:
        from datetime import date
        fecha = str(date.today())

    gasto = GastoRepository(get_db()).create(descripcion, monto, categoria, fecha)
    return ok(gasto, 201)


@app.get("/gastos/<int:gasto_id>")
def obtener(gasto_id: int):
    gasto = GastoRepository(get_db()).get_by_id(gasto_id)
    if not gasto:
        return err(f"Gasto #{gasto_id} no encontrado.", 404)
    return ok(gasto)


@app.put("/gastos/<int:gasto_id>")
def actualizar(gasto_id: int):
    body = request.get_json(silent=True)
    if not body:
        return err("El cuerpo debe ser JSON.")
    db = get_db()
    repo = GastoRepository(db)
    if not repo.get_by_id(gasto_id):
        return err(f"Gasto #{gasto_id} no encontrado.", 404)
    monto = body.get("monto")
    if monto is not None:
        try:
            monto = float(monto)
        except (ValueError, TypeError):
            return err("'monto' debe ser un número.")
    gasto = repo.update(gasto_id,
                        descripcion=body.get("descripcion"),
                        monto=monto,
                        categoria=body.get("categoria"),
                        fecha=body.get("fecha"))
    return ok(gasto)


@app.delete("/gastos/<int:gasto_id>")
def eliminar(gasto_id: int):
    db = get_db()
    repo = GastoRepository(db)
    if not repo.get_by_id(gasto_id):
        return err(f"Gasto #{gasto_id} no encontrado.", 404)
    repo.delete(gasto_id)
    return ok({"mensaje": f"Gasto #{gasto_id} eliminado correctamente."})


# ── Estadísticas ──────────────────────────────────────────────────────────────
@app.get("/estadisticas")
def estadisticas():
    stats = GastoRepository(get_db()).estadisticas()
    return ok(stats)


# ── Importar CSV ──────────────────────────────────────────────────────────────
@app.post("/gastos/importar-csv")
def importar_csv():
    """
    Importa gastos desde un CSV con columnas:
    descripcion, monto, categoria, fecha
    """
    if "file" not in request.files:
        return err("Se requiere un archivo en el campo 'file'.")

    archivo = request.files["file"]
    contenido = archivo.read().decode("utf-8")
    reader = csv.DictReader(io.StringIO(contenido))

    db = get_db()
    repo = GastoRepository(db)
    importados = 0
    errores = []

    for i, row in enumerate(reader, start=2):
        try:
            repo.create(
                descripcion=row["descripcion"].strip(),
                monto=float(row["monto"]),
                categoria=row.get("categoria", "general").strip().lower(),
                fecha=row.get("fecha", "").strip(),
            )
            importados += 1
        except Exception as e:
            errores.append({"fila": i, "error": str(e)})

    return ok({
        "importados": importados,
        "errores": errores,
        "mensaje": f"{importados} gastos importados correctamente."
    })


# ── Init ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    init_db()
    print("Base de datos lista.")
    print("API corriendo en http://127.0.0.1:5000")
    app.run(debug=True, port=5000)
