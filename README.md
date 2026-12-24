# TourBot Tenerife

Asistente turístico de Tenerife con un LLM de OpenAI (`gpt-4.1-mini`). Responde a partir de la guía `data/TENERIFE.pdf` (RAG con FAISS), recuerda la conversación y consulta la previsión del tiempo con la herramienta `get_weather` (Open-Meteo).

## Archivos

| Archivo | Qué es |
|---|---|
| `notebook.ipynb` | Notebook principal: carga, indexación, ejemplos y evaluación |
| `tourbot.py` | Código del asistente |
| `app.py` | Chat web (Gradio) |
| `data/TENERIFE.pdf` | Guía turística |
| `preguntas_evaluacion.json` | Preguntas de la evaluación |
| `INFORME.md` | Informe final |

## Instalación

```bash
python -m venv .venv
.venv\Scripts\activate           # Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env           # Linux/Mac: cp .env.example .env
```

Escribe tu clave en `.env` (`OPENAI_API_KEY=sk-...`).

## Uso

```bash
jupyter notebook notebook.ipynb  # notebook
python app.py                    # chat web en http://127.0.0.1:7860
```

Sin acceso a internet para el tiempo, pon `WEATHER_MODE=simulado` en `.env`.
