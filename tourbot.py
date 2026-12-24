"""TourBot: asistente turístico de Tenerife.

Todo el sistema en un solo módulo, en cuatro partes:

1. Configuración (parámetros del modelo y API key desde ``.env``).
2. RAG: carga de la guía, chunking, embeddings e índice FAISS.
3. Herramienta ``get_weather`` (Pydantic, gestión de errores y log).
4. ``TourBot``: diálogo multiturno que combina las dos cosas.
"""

import json
import os
import re
import time
from datetime import date
from pathlib import Path

import faiss
import numpy as np
import requests
from dotenv import load_dotenv
from openai import OpenAI, OpenAIError
from pydantic import BaseModel, Field, ValidationError

ROOT = Path(__file__).parent
load_dotenv(ROOT / ".env")

# --------------------------------------------------------------------------- #
# 1. Configuración
# --------------------------------------------------------------------------- #
CHAT_MODEL = os.getenv("CHAT_MODEL", "gpt-4o-mini")
EMBED_MODEL = os.getenv("EMBED_MODEL", "text-embedding-3-small")
TEMPERATURE = float(os.getenv("TEMPERATURE", "0.2"))  # baja: fiel a la guía
TOP_P = float(os.getenv("TOP_P", "1.0"))
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "600"))
CHUNK_CHARS = 1200  # tamaño máximo de un chunk, en caracteres
TOP_K = 4  # chunks que se recuperan por pregunta
MAX_HISTORY = 10  # mensajes de historial que se envían (5 turnos)
WEATHER_MODE = os.getenv("WEATHER_MODE", "real")  # "real" (Open-Meteo) o "simulado"

GUIDE_DIR = ROOT / "data"
STORAGE = ROOT / "storage"
TOOL_LOG = ROOT / "logs" / "tool_calls.jsonl"


def get_client() -> OpenAI:
    """Cliente de OpenAI con la API key del entorno (nunca escrita en el código)."""
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        raise RuntimeError("Falta OPENAI_API_KEY. Cópiala en el fichero .env (ver .env.example).")
    return OpenAI(api_key=key)


# --------------------------------------------------------------------------- #
# 2. RAG
# --------------------------------------------------------------------------- #
def load_guide(folder: Path = GUIDE_DIR) -> list[tuple[str, str]]:
    """Lee la guía. Devuelve pares (etiqueta, texto): uno por fichero, o uno por página en PDF."""
    parts = []
    for path in sorted(folder.iterdir()):
        if path.suffix.lower() == ".pdf":
            from pypdf import PdfReader

            for n, page in enumerate(PdfReader(path).pages, start=1):
                parts.append((f"p. {n}", page.extract_text() or ""))
        elif path.suffix.lower() in (".md", ".txt"):
            parts.append(("", path.read_text(encoding="utf-8")))
    if not parts:
        raise FileNotFoundError(f"No hay ninguna guía (.pdf, .md o .txt) en {folder}")
    return parts


def make_chunks(parts: list[tuple[str, str]], max_chars: int = CHUNK_CHARS) -> list[dict]:
    """Divide la guía en chunks.

    Se corta por encabezados (cada sección de la guía es un tema) y, dentro de
    cada sección, se agrupan párrafos hasta ``max_chars``. Así un chunk nunca
    mezcla dos temas ni corta un párrafo por la mitad.
    """
    chunks = []
    for label, text in parts:
        section = label or "Introducción"
        for block in re.split(r"\n(?=#+ )", text):
            lines = block.strip().splitlines()
            if lines and lines[0].startswith("#"):
                section = lines[0].lstrip("# ").strip()
                if label:
                    section = f"{section} ({label})"
                lines = lines[1:]
            current = ""
            for para in "\n".join(lines).split("\n\n"):
                para = para.strip()
                if not para:
                    continue
                if current and len(current) + len(para) > max_chars:
                    chunks.append({"id": len(chunks), "section": section, "text": current})
                    current = ""
                current = f"{current}\n\n{para}".strip()
            if current:
                chunks.append({"id": len(chunks), "section": section, "text": current})
    return chunks


class GuideIndex:
    """Embeddings de los chunks en un índice FAISS (similitud coseno)."""

    def __init__(self, client: OpenAI, chunks: list[dict]):
        self.client = client
        self.chunks = chunks
        cache_chunks, cache_index = STORAGE / "chunks.json", STORAGE / "index.faiss"
        # Si la guía no ha cambiado, se reutiliza el índice guardado (sin gastar API).
        if cache_index.exists() and cache_chunks.exists() and \
                json.loads(cache_chunks.read_text(encoding="utf-8")) == chunks:
            self.index = faiss.read_index(str(cache_index))
        else:
            vectors = self.embed([f"{c['section']}\n{c['text']}" for c in chunks])
            self.index = faiss.IndexFlatIP(vectors.shape[1])
            self.index.add(vectors)
            STORAGE.mkdir(exist_ok=True)
            faiss.write_index(self.index, str(cache_index))
            cache_chunks.write_text(json.dumps(chunks, ensure_ascii=False), encoding="utf-8")

    def embed(self, texts: list[str]) -> np.ndarray:
        """Embeddings normalizados: el producto interno equivale al coseno."""
        response = self.client.embeddings.create(model=EMBED_MODEL, input=texts)
        vectors = np.array([d.embedding for d in response.data], dtype="float32")
        return vectors / np.linalg.norm(vectors, axis=1, keepdims=True)

    def search(self, query: str, k: int = TOP_K) -> list[tuple[dict, float]]:
        """Los ``k`` chunks más parecidos a la pregunta, con su similitud."""
        scores, ids = self.index.search(self.embed([query]), k)
        return [(self.chunks[i], float(s)) for s, i in zip(scores[0], ids[0], strict=True) if i != -1]


# --------------------------------------------------------------------------- #
# 3. Herramienta get_weather
# --------------------------------------------------------------------------- #
class WeatherArgs(BaseModel):
    """Argumentos de get_weather. De aquí sale el JSON Schema que ve el modelo."""

    fecha: str = Field(description="Fecha en formato YYYY-MM-DD")
    lugar: str = Field(
        default="Santa Cruz de Tenerife",
        description="Municipio de Tenerife (p. ej. Puerto de la Cruz, Adeje) o 'Teide'",
    )


WEATHER_TOOL = {
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Previsión del tiempo para una fecha (desde hoy hasta 15 días). "
        "Úsala siempre que pregunten por el tiempo.",
        "parameters": WeatherArgs.model_json_schema(),
    },
}

WEATHER_CODES = {0: "despejado", 1: "casi despejado", 2: "parcialmente nublado", 3: "nublado",
                 45: "niebla", 51: "llovizna", 61: "lluvia débil", 63: "lluvia",
                 65: "lluvia fuerte", 71: "nieve", 80: "chubascos", 95: "tormenta"}
# El geocodificador no conoce espacios naturales: el Teide va con coordenadas fijas.
PLACES = {"teide": ("Parque Nacional del Teide", 28.2236, -16.6309)}


def _get_json(url: str, params: dict) -> dict:
    """GET con un reintento si falla la red."""
    for attempt in range(2):
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.RequestException:
            if attempt == 1:
                raise
            time.sleep(1)


def get_weather(fecha: str, lugar: str = "Santa Cruz de Tenerife") -> dict:
    """Previsión diaria. Lanza ValueError si la fecha o el lugar no son válidos."""
    day = date.fromisoformat(fecha)  # ValueError si el formato no es YYYY-MM-DD
    days = (day - date.today()).days
    if days < 0:
        raise ValueError(f"La fecha {fecha} ya ha pasado: solo hay previsiones futuras.")
    if days > 15:
        raise ValueError("Solo hay previsión hasta 15 días vista.")

    if WEATHER_MODE == "simulado":  # para trabajar sin internet; siempre igual por fecha
        seed = sum(map(ord, fecha + lugar))
        return {"lugar": lugar, "fecha": fecha, "estado": ["despejado", "nublado", "lluvia débil"][seed % 3],
                "max_c": 18 + seed % 8, "min_c": 12 + seed % 5, "lluvia_pct": seed % 60,
                "fuente": "simulación"}

    match = next((v for k, v in PLACES.items() if k in lugar.lower()), None)
    if match:
        name, lat, lon = match
    else:
        geo = _get_json("https://geocoding-api.open-meteo.com/v1/search",
                        {"name": lugar, "count": 1, "language": "es", "countryCode": "ES"})
        if not geo.get("results"):
            raise ValueError(f"No encuentro el lugar '{lugar}'.")
        place = geo["results"][0]
        name, lat, lon = place["name"], place["latitude"], place["longitude"]

    daily = _get_json("https://api.open-meteo.com/v1/forecast", {
        "latitude": lat, "longitude": lon, "timezone": "auto", "start_date": fecha, "end_date": fecha,
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max",
    })["daily"]
    return {"lugar": name, "fecha": fecha,
            "estado": WEATHER_CODES.get(daily["weather_code"][0], "variable"),
            "max_c": daily["temperature_2m_max"][0], "min_c": daily["temperature_2m_min"][0],
            "lluvia_pct": daily["precipitation_probability_max"][0], "fuente": "Open-Meteo"}


def run_tool(name: str, arguments: str) -> dict:
    """Ejecuta una tool call del modelo. Nunca lanza: los errores vuelven al modelo."""
    start = time.time()
    try:
        if name != "get_weather":
            raise ValueError(f"Herramienta desconocida: {name}")
        args = WeatherArgs.model_validate_json(arguments)
        result = {"ok": True, **get_weather(args.fecha, args.lugar)}
    except ValidationError:
        result = {"ok": False, "error": "Argumentos no válidos (se espera fecha YYYY-MM-DD)."}
    except ValueError as e:
        result = {"ok": False, "error": str(e)}
    except requests.RequestException:
        result = {"ok": False, "error": "El servicio del tiempo no responde ahora mismo."}

    TOOL_LOG.parent.mkdir(exist_ok=True)
    with TOOL_LOG.open("a", encoding="utf-8") as log:
        log.write(json.dumps({"hora": time.strftime("%Y-%m-%d %H:%M:%S"), "tool": name,
                              "argumentos": arguments, "ok": result["ok"],
                              "error": result.get("error"),
                              "ms": round((time.time() - start) * 1000)}, ensure_ascii=False) + "\n")
    return result


# --------------------------------------------------------------------------- #
# 4. Asistente
# --------------------------------------------------------------------------- #
SYSTEM_PROMPT = """Eres TourBot, un robot guía turístico de Tenerife, simpático y práctico.
Hoy es {hoy}.
- Responde solo con la información de la guía que recibes entre <guia> y </guia>.
  Si la respuesta no está en la guía, dilo y no te la inventes.
- Cita los fragmentos que uses con su número entre corchetes, por ejemplo [2].
- Si preguntan por el tiempo, llama a get_weather con la fecha en formato YYYY-MM-DD
  (calcúlala a partir de hoy) y el lugar si lo mencionan. Si devuelve un error,
  explícaselo al usuario.
- Responde en el idioma del usuario, de forma breve y clara."""


class TourBot:
    """Asistente con memoria: guarda las últimas preguntas y respuestas."""

    def __init__(self, client: OpenAI, index: GuideIndex):
        self.client = client
        self.index = index
        self.history: list[dict] = []

    def reset(self) -> None:
        self.history = []

    def ask(self, question: str) -> dict:
        """Responde una pregunta. Devuelve respuesta, fuentes, herramientas usadas y tiempo."""
        start = time.time()
        # Recuperación: se añade la pregunta anterior para entender "¿y cómo llego?"
        previous = [m["content"] for m in self.history if m["role"] == "user"][-1:]
        hits = self.index.search(" ".join(previous + [question]))
        guide = "\n\n".join(f"[{n}] ({c['section']})\n{c['text']}" for n, (c, _) in enumerate(hits, 1))

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT.format(hoy=date.today().isoformat())},
            *self.history[-MAX_HISTORY:],  # control de longitud del historial
            {"role": "user", "content": f"<guia>\n{guide}\n</guia>\n\nPregunta: {question}"},
        ]
        tools_used = []
        try:
            for round_ in range(4):  # como mucho 3 rondas de herramientas
                extra = {"tools": [WEATHER_TOOL]} if round_ < 3 else {}
                response = self.client.chat.completions.create(
                    model=CHAT_MODEL, messages=messages, temperature=TEMPERATURE,
                    top_p=TOP_P, max_tokens=MAX_TOKENS, **extra)
                msg = response.choices[0].message
                if not msg.tool_calls:
                    break
                messages.append(msg.model_dump(exclude_none=True))
                for call in msg.tool_calls:
                    result = run_tool(call.function.name, call.function.arguments)
                    tools_used.append({"tool": call.function.name,
                                       "argumentos": call.function.arguments, **result})
                    messages.append({"role": "tool", "tool_call_id": call.id,
                                     "content": json.dumps(result, ensure_ascii=False)})
            answer = msg.content or ""
        except OpenAIError as e:
            return {"answer": f"⚠️ Error al contactar con OpenAI ({type(e).__name__}). "
                              "Revisa la API key y la conexión.",
                    "sources": [], "tools": tools_used, "hits": hits, "seconds": 0}

        # En la memoria se guarda la pregunta limpia (sin los fragmentos de la guía)
        self.history += [{"role": "user", "content": question},
                         {"role": "assistant", "content": answer}]
        self.history = self.history[-MAX_HISTORY:]
        sources = [f"[{n}] {c['section']}" for n, (c, _) in enumerate(hits, 1) if f"[{n}]" in answer]
        return {"answer": answer, "sources": sources, "tools": tools_used, "hits": hits,
                "seconds": round(time.time() - start, 1)}


def create_bot() -> TourBot:
    """Monta todo el sistema: cliente, guía, índice y asistente."""
    client = get_client()
    return TourBot(client, GuideIndex(client, make_chunks(load_guide())))
