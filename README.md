# TourBot Tenerife

Asistente turístico de Tenerife con un LLM de OpenAI (`gpt-4.1-mini`). Responde a partir de la guía `data/TENERIFE.pdf` (RAG con FAISS), recuerda la conversación y consulta la previsión del tiempo con la herramienta `get_weather` (Open-Meteo).

## Archivos

| Archivo | Qué es |
|---|---|
| `notebook.ipynb` | Notebook principal: carga, indexación, ejemplos y evaluación |
| `tourbot.py` | Código del asistente |
| `app.py` | Chat web (Gradio) |
| `data/TENERIFE.pdf` | Guía turística |
| `INFORME.md` | Informe final |
