# Expense Tracker API — Flask + SQLite

> **API REST para registro y análisis de gastos personales. CRUD completo con filtros, estadísticas automáticas e importación desde CSV.**

Parte del ecosistema de finanzas personales:
[Savings Goal Tracker CLI](https://github.com/sssexpistols/savings-goal-tracker) · [Expense Analyzer](https://github.com/sssexpistols/expense-analyzer) · [Expense Tracker API](.)

---

## Características

- CRUD completo de gastos con validación de datos
- Filtros por categoría y mes en el endpoint de listado
- Endpoint `/estadisticas` con resumen por categoría, por mes y mayor gasto
- Importación masiva desde CSV via `POST /gastos/importar-csv`
- Respuestas JSON estructuradas con formato `{ ok, data }` / `{ ok, error }`
- Inicialización automática de base de datos en primer uso
- Script `generar_datos.py` incluido con 150 registros de ejemplo reales

---

## Stack Técnico

| Tecnología | Uso |
|------------|-----|
| Python 3.10+ | Lenguaje principal |
| Flask 3.x | Framework web para la API REST |
| SQLite | Persistencia de datos (stdlib) |

---

## Instalación

```bash
git clone https://github.com/sssexpistols/expense-tracker-api
cd expense-tracker-api
pip install flask

# Cargar datos de ejemplo (150 registros)
python generar_datos.py

# Iniciar la API
python app.py
```

La API queda disponible en `http://127.0.0.1:5000`

---

## Endpoints

| Método | Ruta | Descripción |
|--------|------|-------------|
| `GET` | `/` | Información de la API y lista de endpoints |
| `GET` | `/health` | Estado del servidor y conteo de registros en DB |
| `GET` | `/gastos` | Listar gastos (`?categoria=` `?mes=YYYY-MM`) |
| `POST` | `/gastos` | Registrar nuevo gasto |
| `GET` | `/gastos/<id>` | Obtener gasto por ID |
| `PUT` | `/gastos/<id>` | Actualizar gasto existente |
| `DELETE` | `/gastos/<id>` | Eliminar gasto |
| `GET` | `/estadisticas` | Resumen: total, por categoría, por mes, mayor gasto |
| `POST` | `/gastos/importar-csv` | Importar múltiples gastos desde archivo CSV |

---

## Ejemplos de uso

### Registrar un gasto

```bash
curl -X POST http://localhost:5000/gastos \
  -H "Content-Type: application/json" \
  -d '{
    "descripcion": "Metro CDMX",
    "monto": 10,
    "categoria": "transporte",
    "fecha": "2024-06-01"
  }'
```

```json
{
  "ok": true,
  "data": {
    "id": 1,
    "descripcion": "Metro CDMX",
    "monto": 10.0,
    "categoria": "transporte",
    "fecha": "2024-06-01",
    "created_at": "2024-06-01 09:00:00"
  }
}
```

### Listar con filtros

```bash
# Por categoría
curl "http://localhost:5000/gastos?categoria=transporte"

# Por mes
curl "http://localhost:5000/gastos?mes=2024-06"

# Combinado
curl "http://localhost:5000/gastos?categoria=alimentacion&mes=2024-03"
```

### Ver estadísticas

```bash
curl http://localhost:5000/estadisticas
```

```json
{
  "ok": true,
  "data": {
    "total_gastado": 33053.54,
    "num_registros": 145,
    "por_categoria": [
      { "categoria": "servicios", "total": 6518.84, "num_gastos": 21 },
      { "categoria": "salud",     "total": 6163.04, "num_gastos": 21 }
    ],
    "por_mes": [
      { "mes": "2024-01", "total": 2481.32, "num_gastos": 11 }
    ],
    "mayor_gasto": {
      "id": 42, "descripcion": "Tenis", "monto": 946.22, "categoria": "ropa"
    }
  }
}
```

### Importar CSV

```bash
curl -X POST http://localhost:5000/gastos/importar-csv \
  -F "file=@gastos_ejemplo.csv"
```

---

## Categorías válidas

`alimentacion` · `transporte` · `educacion` · `entretenimiento` · `salud` · `servicios` · `ropa` · `general`

---

## Estructura del Proyecto

```
expense-tracker-api/
├── app.py            # Rutas Flask: endpoints, validación y respuestas JSON
├── database.py       # Conexión SQLite e inicialización del esquema
├── models.py         # GastoRepository: operaciones CRUD y estadísticas
├── generar_datos.py  # Script de seed: genera CSV y puebla la base de datos
├── gastos_ejemplo.csv # 150 registros de gastos ficticios para pruebas
├── gastos.db         # Base de datos SQLite (generada automáticamente)
├── requirements.txt
└── README.md
```

### Decisiones de diseño

- **Respuestas uniformes**: todos los endpoints devuelven `{ ok: bool, data/error }` para facilitar el consumo desde cualquier cliente.
- **Repository Pattern**: `GastoRepository` en `models.py` encapsula toda la lógica de acceso a datos, manteniendo las rutas limpias.
- **Validación en capa de ruta**: los campos requeridos y tipos de datos se validan antes de llegar al repositorio.

---

## Autor

**Gabriel Valderrama** — Estudiante de Ingeniería en Informática · UPIICSA – IPN

[![LinkedIn](https://img.shields.io/badge/LinkedIn-angel--gabriel--valderrama-blue?logo=linkedin)](https://linkedin.com/in/angel-gabriel-valderrama)
[![GitHub](https://img.shields.io/badge/GitHub-sssexpistols-black?logo=github)](https://github.com/sssexpistols)
