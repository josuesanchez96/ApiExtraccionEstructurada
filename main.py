import json
import os
from enum import Enum
from typing import List

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from groq import Groq
from pydantic import BaseModel, Field

# Cargar variables de entorno desde .env
load_dotenv()

app = FastAPI(title="Extractor API", version="2.0.0")

# Cliente Groq
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
MODEL = "llama-3.3-70b-versatile"


# --------- Models (Request / Response) ---------

class ExtractRequest(BaseModel):
    text: str = Field(..., min_length=1)
    domain: str = Field(..., min_length=1)


class EntityType(str, Enum):
    PERSON = "PERSON"
    ORG = "ORG"
    DATE = "DATE"
    LOCATION = "LOCATION"
    OTHER = "OTHER"


class Entity(BaseModel):
    name: str
    type: EntityType

    class Config:
        extra = "forbid"


class ExtractResponse(BaseModel):
    summary: str
    entities: List[Entity]
    actions: List[str]
    confidence: float = Field(..., ge=0, le=1)
    needs_clarification: bool
    clarifying_questions: List[str]

    class Config:
        extra = "forbid"


# --------- System prompt ---------

SYSTEM_PROMPT = """
Eres un motor de extracción de información estructurada. Analiza el texto del usuario y devuelve ÚNICAMENTE un objeto JSON válido con esta estructura exacta:

{
  "summary": "<resumen del texto en máximo 60 palabras>",
  "entities": [
    {"name": "<nombre>", "type": "<PERSON|ORG|DATE|LOCATION|OTHER>"}
  ],
  "actions": ["<acción requerida o solicitada en el texto>"],
  "confidence": <número entre 0.0 y 1.0>,
  "needs_clarification": <true|false>,
  "clarifying_questions": ["<pregunta si needs_clarification es true>"]
}

Reglas:
- `summary`: resumen fiel al texto, sin inventar, máximo 60 palabras.
- `entities`: extrae personas, organizaciones, fechas y lugares mencionados.
- `actions`: frases que implican tareas o solicitudes claras.
- `confidence`: 1.0 si el texto es completo y claro; baja el score si faltan datos.
- `needs_clarification`: true si el texto tiene menos de 8 palabras, es ambiguo o le faltan datos clave para el dominio indicado.
- `clarifying_questions`: 2 a 4 preguntas útiles si needs_clarification es true, lista vacía si es false.
- NO agregues texto fuera del JSON. No uses markdown. Solo el objeto JSON.

Dominios especiales:
- "universidad": verifica que haya fecha, hora, lugar, persona responsable y objetivo del evento.
- "soporte": verifica que mencione el error exacto, el sistema afectado y el entorno (producción/dev/qa).
- "ventas": verifica que incluya cliente/empresa, producto/servicio, presupuesto/precio y próximo paso.
""".strip()


# --------- Endpoint ---------

@app.post("/extract", response_model=ExtractResponse)
def extract(payload: ExtractRequest):
    text = payload.text.strip()
    domain = payload.domain.strip()

    user_message = f"Dominio: {domain}\n\nTexto:\n{text}"

    try:
        completion = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_message},
            ],
            temperature=0.2,
            max_tokens=1024,
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Error al contactar Groq: {e}")

    raw = completion.choices[0].message.content.strip()

    # Limpiar posibles bloques markdown que el modelo incluya de todas formas
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        raise HTTPException(
            status_code=500,
            detail=f"El modelo no devolvió JSON válido: {e}\nRespuesta raw: {raw[:300]}",
        )

    # Validar y retornar vía Pydantic
    try:
        return ExtractResponse(**data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Respuesta con estructura inválida: {e}")