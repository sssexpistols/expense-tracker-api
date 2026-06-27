"""
generar_datos.py — Genera CSV de gastos de ejemplo y los carga en la DB.
Corre esto UNA VEZ para tener datos con los cuales probar la API:

    python generar_datos.py
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path
from database import init_db, get_db
from models import GastoRepository

random.seed(42)

GASTOS_POR_CATEGORIA = {
    "alimentacion": [
        ("OXXO", 85), ("Comida del camión", 40), ("Mercado", 320),
        ("McDonald's", 135), ("Rappi", 180), ("Frutas y verduras", 95),
        ("Panadería", 55), ("Cafetería UPIICSA", 60),
    ],
    "transporte": [
        ("Metro CDMX", 10), ("Uber", 95), ("Metrobús", 7),
        ("Gasolina", 450), ("Taxi", 70), ("Recarga CDMX", 50),
    ],
    "educacion": [
        ("Libros IPN", 250), ("Curso Udemy Python", 199),
        ("Material de laboratorio", 180), ("Impresiones tarea", 35),
        ("Cuota escolar", 0), ("USB 32GB", 120),
    ],
    "entretenimiento": [
        ("Netflix", 149), ("Spotify", 99), ("Cine", 90),
        ("Videojuego Steam", 299), ("YouTube Premium", 89),
    ],
    "salud": [
        ("Farmacia", 180), ("Consulta médica", 400),
        ("Vitaminas", 210), ("Gym", 350),
    ],
    "servicios": [
        ("Internet Totalplay", 499), ("Luz CFE", 320),
        ("Agua", 150), ("Celular Telcel", 299),
    ],
    "ropa": [
        ("Playera", 180), ("Tenis", 850), ("Calcetines", 65),
    ],
    "general": [
        ("Amazon", 450), ("Cosas del cuarto", 200), ("Misceláneos", 80),
    ],
}

def fecha_aleatoria(inicio: date, fin: date) -> str:
    delta = (fin - inicio).days
    return str(inicio + timedelta(days=random.randint(0, delta)))

inicio = date(2024, 1, 1)
fin = date(2024, 12, 31)

filas = []
for _ in range(150):
    cat = random.choice(list(GASTOS_POR_CATEGORIA.keys()))
    desc, base_monto = random.choice(GASTOS_POR_CATEGORIA[cat])
    monto = round(base_monto * random.uniform(0.85, 1.20), 2)
    if monto == 0:
        monto = 0.0
    filas.append({
        "descripcion": desc,
        "monto": monto,
        "categoria": cat,
        "fecha": fecha_aleatoria(inicio, fin),
    })

# Guardar CSV
csv_path = Path(__file__).parent / "gastos_ejemplo.csv"
with open(csv_path, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["descripcion", "monto", "categoria", "fecha"])
    writer.writeheader()
    writer.writerows(filas)

print(f"CSV creado: {csv_path} ({len(filas)} registros)")

# Cargar en la base de datos
init_db()
db = get_db()
repo = GastoRepository(db)
for fila in filas:
    if fila["monto"] > 0:
        repo.create(fila["descripcion"], fila["monto"], fila["categoria"], fila["fecha"])

stats = repo.estadisticas()
print(f"DB cargada: {stats['num_registros']} gastos, total ${stats['total_gastado']:,.2f}")
print("Listo. Ahora corre: python app.py")
