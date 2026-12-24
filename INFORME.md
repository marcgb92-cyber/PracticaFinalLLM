## 1. Objetivo

Crear un asistente turístico de Tenerife que responda con información de una guía (RAG), mantenga el contexto de la conversación y consulte la previsión del tiempo mediante una llamada a función. El código está en `tourbot.py` y se ejecuta desde `notebook.ipynb`; `app.py` ofrece además un chat web.

## 2. Limitaciones

* Las métricas son automáticas y sencillas (búsqueda de palabras); no comprueban a fondo si cada frase es fiel a la guía.
* 12 preguntas son pocas para sacar conclusiones firmes.
* La memoria olvida todo lo anterior a los últimos 5 turnos.
* La previsión es diaria y de un único punto por lugar.
* La guía usada es un ejemplo con información general; los resultados cambiarán con la guía oficial.

## 3. Mejoras futuras

* Búsqueda híbrida (palabras clave + embeddings) para mejorar la recuperación.
* Resumir la conversación antigua en lugar de olvidarla.
* Respuestas en streaming y más herramientas (horarios de guaguas, mapas).
* Evaluación con más preguntas y revisión manual.
