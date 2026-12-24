## 1. Objetivo

Crear un asistente turístico de Tenerife que responda con información de una guía (RAG), mantenga el contexto de la conversación y consulte la previsión del tiempo mediante una llamada a función. El código está en `tourbot.py` y se ejecuta desde `notebook.ipynb`; `app.py` ofrece además un chat web.

## 2. Diseño y decisiones técnicas

* **Modelo:** `gpt-4.1-mini` de OpenAI, con `temperature=0.2` para que se ciña a la guía, `top_p=1.0` y `max_tokens=600`. La API key se lee del fichero `.env`, que no se sube al repositorio.
* **Chunking:** la guía (`TENERIFE.pdf`) está organizada por lugares que empiezan por «•». Cada lugar es una sección y se divide en chunks de 1,200 caracteres como máximo, de modo que un chunk no mezcla lugares aunque ocupe varias páginas.
* **Embeddings e índice:** `text-embedding-3-small` y FAISS (similitud coseno). Por cada pregunta se recuperan los 4 chunks más parecidos y el modelo cita la fuente con [n]. El índice se guarda en disco y solo se recalcula si cambia la guía.
* **Memoria:** se envían las últimas 5 preguntas y respuestas. Para buscar en la guía se usa también la pregunta anterior, así se entienden preguntas como «¿y dónde veo el atardecer allí?».
* **`get_weather`:** argumentos validados con Pydantic (`fecha`, `lugar`), previsión de Open-Meteo, errores devueltos al modelo para que los explique (fecha incorrecta, pasada o a más de 15 días, lugar desconocido, fallo de red) y registro de cada llamada en `logs/tool_calls.jsonl`.

## 3. Resultados

Evaluación con 12 preguntas fijas (`preguntas_evaluacion.json`): 7 sobre la guía, 3 del tiempo (una con error esperado) y 2 fuera de la guía.

| Métrica | Resultado |
|---|---|
| Recuperación correcta | _[completar]_ % |
| Cita la fuente | _[completar]_ % |
| Palabras clave | _[completar]_ % |
| Herramienta correcta | _[completar]_ % |
| Reconoce que no lo sabe | _[completar]_ % |

## 4. Limitaciones

* Las métricas son automáticas y sencillas (búsqueda de palabras); no comprueban a fondo si cada frase es fiel a la guía.
* 12 preguntas son pocas para sacar conclusiones firmes.
* La memoria olvida todo lo anterior a los últimos 5 turnos.
* La previsión es diaria y de un único punto por lugar.

## 5. Mejoras futuras

* Búsqueda híbrida (palabras clave + embeddings) para mejorar la recuperación.
* Resumir la conversación antigua en lugar de olvidarla.
* Respuestas en streaming y más herramientas (horarios de guaguas, mapas).
* Evaluación con más preguntas y revisión manual.
