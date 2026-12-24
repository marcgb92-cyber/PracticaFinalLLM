# TourBot Tenerife 🤖

Asistente turístico de Tenerife hecho con un LLM de OpenAI. Responde a partir de una guía turística (RAG), recuerda la conversación y consulta la previsión del tiempo con una herramienta (`get_weather`).

## Archivos

| Archivo | Qué es |
|---|---|
| `notebook.ipynb` | Notebook principal: todo el proceso paso a paso, con ejemplos y evaluación |
| `tourbot.py` | El código del asistente (RAG, herramienta y memoria) |
| `app.py` | Interfaz web de chat (Gradio) |
| `data/guia_tenerife.md` | Guía turística (aquí va la del profesorado) |
| `preguntas_evaluacion.json` | 12 preguntas fijas para evaluar |
| `INFORME.md` | Informe final |

## Cómo funciona

1. **RAG.** La guía se divide en trozos por secciones (máx. 1,200 caracteres). Cada trozo se convierte en un vector con `text-embedding-3-small` y se guarda en un índice FAISS. Para cada pregunta se recuperan los 4 trozos más parecidos y se pasan al modelo, que cita la fuente con [n].
2. **Memoria.** Se guardan las últimas 5 preguntas y respuestas y se envían con cada pregunta nueva.
3. **Herramienta.** `get_weather(fecha, lugar)` consulta Open-Meteo (gratis, sin clave). Los argumentos se validan con Pydantic, los errores (fecha mal escrita, pasada o a más de 15 días, lugar desconocido, fallo de red) se devuelven al modelo para que los explique, y cada llamada se guarda en `logs/tool_calls.jsonl`.

Modelo: `gpt-4o-mini` con `temperature=0.2`, `top_p=1.0` y `max_tokens=600`.

## Instalación

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # y escribe tu OPENAI_API_KEY
```

## Uso

**Notebook:**

```bash
jupyter notebook notebook.ipynb
```

Ejecuta las celdas en orden. La primera vez crea el índice de la guía; después lo reutiliza.

**Chat web:**

```bash
python app.py                    # abre http://127.0.0.1:7860
```

**Sin internet para el tiempo:** pon `WEATHER_MODE=simulado` en `.env`.

## Cambiar la guía

Copia la guía del profesorado (PDF, Markdown o TXT) en `data/` y borra `guia_tenerife.md`. La guía actual es un ejemplo con información general y orientativa. Si cambias la guía, revisa las secciones y palabras esperadas de `preguntas_evaluacion.json`.
