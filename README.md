# 🧠 ApiExtraccionEstructurada

API REST construida con **FastAPI** y **Groq (LLaMA 3.3 70B)** que extrae información estructurada de textos en lenguaje natural: entidades, acciones, resumen, confianza y preguntas aclaratorias.

---

## 📋 Requisitos

- Python 3.10+
- Una cuenta en [Groq Console](https://console.groq.com/) con una API Key

---

## 🚀 Cómo ejecutar el proyecto

### 1. Clonar el repositorio

```bash
git clone https://github.com/tu-usuario/ApiExtraccionEstructurada.git
cd ApiExtraccionEstructurada
```

### 2. Crear y activar el entorno virtual

```bash
# Crear entorno virtual
python -m venv .venv

# Activar (Windows PowerShell)
.venv\Scripts\Activate.ps1

# Activar (Windows CMD)
.venv\Scripts\activate.bat

# Activar (Linux / macOS)
source .venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno

Crea un archivo `.env` en la raíz del proyecto con tu API Key de Groq:

```env
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

> Puedes obtener tu key en [https://console.groq.com/keys](https://console.groq.com/keys)

---

## ▶️ Levantar la API

```bash
.venv\Scripts\uvicorn main:app --reload
```

El servidor quedará disponible en:

| URL | Descripción |
|-----|-------------|
| `http://127.0.0.1:8000` | Raíz de la API |
| `http://127.0.0.1:8000/docs` | Swagger UI interactivo |
| `http://127.0.0.1:8000/redoc` | Documentación ReDoc |

---

## 📡 Endpoint

### `POST /extract`

Recibe un texto y un dominio, y devuelve información estructurada extraída por el LLM.

#### Request body

```json
{
  "text": "string (requerido, mínimo 1 caracter)",
  "domain": "string (requerido, mínimo 1 caracter)"
}
```

**Dominios soportados con validación especial:**

| Dominio | Valida |
|---------|--------|
| `universidad` | Fecha, hora, lugar, persona responsable y objetivo del evento |
| `soporte` | Error exacto, sistema afectado y entorno (prod/dev/qa) |
| `ventas` | Cliente, producto/servicio, presupuesto y próximo paso |
| *(cualquier otro)* | Validación general de suficiencia |

---

## 🧪 Ejemplos de uso

### Ejemplo 1 — Dominio: universidad (texto completo)

```bash
curl -X POST "http://127.0.0.1:8000/extract" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Se convoca a todos los docentes a una reunión con la Dra. Ana Gómez el 15 de abril de 2026 a las 10:00h en el Auditorio Principal. El objetivo es presentar el nuevo plan curricular. Por favor confirmar asistencia.",
    "domain": "universidad"
  }'
```

**Respuesta:**
```json
{
  "summary": "Se convoca a docentes a una reunión con la Dra. Ana Gómez el 15 de abril de 2026 a las 10:00h en el Auditorio Principal para presentar el nuevo plan curricular.",
  "entities": [
    { "name": "Ana Gómez", "type": "PERSON" },
    { "name": "15 de abril de 2026", "type": "DATE" },
    { "name": "Auditorio Principal", "type": "LOCATION" }
  ],
  "actions": [
    "Por favor confirmar asistencia."
  ],
  "confidence": 0.95,
  "needs_clarification": false,
  "clarifying_questions": []
}
```

---

### Ejemplo 2 — Dominio: soporte (texto completo)

```bash
curl -X POST "http://127.0.0.1:8000/extract" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Se reporta una excepción en el módulo de pagos del sistema ERP en el ambiente de producción. El error NullPointerException aparece al intentar procesar una transacción. Se solicita revisión urgente.",
    "domain": "soporte"
  }'
```

**Respuesta:**
```json
{
  "summary": "Se reporta una excepción NullPointerException en el módulo de pagos del ERP en producción al procesar transacciones.",
  "entities": [
    { "name": "ERP", "type": "ORG" }
  ],
  "actions": [
    "Se solicita revisión urgente del módulo de pagos."
  ],
  "confidence": 0.90,
  "needs_clarification": false,
  "clarifying_questions": []
}
```

---

### Ejemplo 3 — Dominio: ventas (texto incompleto → pide aclaración)

```bash
curl -X POST "http://127.0.0.1:8000/extract" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "El cliente quiere comprar algo.",
    "domain": "ventas"
  }'
```

**Respuesta:**
```json
{
  "summary": "El cliente quiere comprar algo. Faltan detalles importantes en el texto.",
  "entities": [],
  "actions": [],
  "confidence": 0.17,
  "needs_clarification": true,
  "clarifying_questions": [
    "¿Cuál es el objetivo principal del texto o solicitud?",
    "¿A quién va dirigido y qué resultado se espera obtener?",
    "¿Qué producto/servicio se ofrece y cuáles son las condiciones (precio, plazo, entrega)?",
    "¿Cuál es el siguiente paso esperado (cotización, llamada, seguimiento, cierre)?"
  ]
}
```

---

### Ejemplo con PowerShell (Windows)

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/extract" `
  -Method POST `
  -ContentType "application/json" `
  -Body '{
    "text": "La reunión con Carlos Pérez será el 5 de mayo a las 9h en la sala de juntas. El objetivo es revisar el presupuesto anual. Deben confirmar asistencia antes del viernes.",
    "domain": "universidad"
  }' | ConvertTo-Json -Depth 5
```

---

## 🗂️ Estructura del proyecto

```
ApiExtraccionEstructurada/
├── main.py              # Aplicación FastAPI + integración Groq
├── requirements.txt     # Dependencias del proyecto
├── .env                 # Variables de entorno (NO subir a git)
├── .gitignore           # Archivos ignorados por git
└── .venv/               # Entorno virtual (NO subir a git)
```

---

## 🔐 Seguridad

- El archivo `.env` está excluido de git mediante `.gitignore`.
- **Nunca compartas ni subas tu `GROQ_API_KEY` a un repositorio público.**

---

## 📄 Respuesta estructurada

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `summary` | `string` | Resumen del texto (máx. 60 palabras) |
| `entities` | `Entity[]` | Lista de entidades (nombre + tipo) |
| `actions` | `string[]` | Acciones o tareas identificadas |
| `confidence` | `float` | Puntuación de confianza entre 0.0 y 1.0 |
| `needs_clarification` | `bool` | Si el texto necesita más información |
| `clarifying_questions` | `string[]` | Preguntas sugeridas (si aplica) |

**Tipos de entidad:** `PERSON` · `ORG` · `DATE` · `LOCATION` · `OTHER`

---

## ⚠️ Códigos de error

| Código | Causa |
|--------|-------|
| `422` | Request inválido (campos faltantes o vacíos) |
| `500` | El modelo devolvió un JSON con estructura inválida |
| `502` | Error de conexión con la API de Groq |
