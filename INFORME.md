# Informe final: TourBot Tenerife

**Autor/a:** _[nombre]_ · **Fecha:** _[fecha]_

## 1. Objetivo

Crear un asistente turístico de Tenerife que responda con información de una guía (RAG), mantenga el contexto de la conversación y consulte la previsión del tiempo mediante una llamada a función. El código está en `tourbot.py` y se ejecuta desde `notebook.ipynb`; `app.py` ofrece además un chat web.

## 2. Diseño

```
pregunta ──► búsqueda en FAISS (pregunta actual + anterior) ──► 4 fragmentos [1..4]
                                                                   │
  historial (últimos 10 mensajes) + fragmentos + pregunta ──► gpt-4o-mini
                                                                   │
                         ┌── pide get_weather ──► Open-Meteo ──► resultado o error ──┐
                         │                                                           │
                         └────────────────── respuesta con citas [n] ◄───────────────┘
```

## 3. Decisiones técnicas

**Modelo.** `gpt-4o-mini` de OpenAI, barato y rápido, suficiente para responder con un contexto dado. `temperature=0.2` para que se ciña a la guía; `top_p=1.0` para controlar la aleatoriedad con un solo parámetro; `max_tokens=600`. La API key se lee de `.env`, que no se sube al repositorio.

**Chunking.** La guía se corta por encabezados, porque cada sección trata un tema, y dentro de cada sección se agrupan párrafos hasta 1,200 caracteres. Un trozo nunca mezcla temas ni corta un párrafo. Cada trozo guarda el nombre de su sección, que se añade al texto antes de calcular el embedding y sirve para citar.

**Embeddings e índice.** `text-embedding-3-small` y FAISS `IndexFlatIP` con vectores normalizados (similitud coseno exacta). Con una guía de este tamaño la búsqueda exacta es inmediata. El índice se guarda en disco y solo se recalcula si cambia la guía.

**Memoria.** Se guardan las últimas 10 entradas (5 preguntas y sus respuestas), sin los fragmentos de la guía, para no gastar tokens. Para buscar en la guía se usa la pregunta actual junto con la anterior, de forma que "¿hay algún sendero fácil allí?" encuentra el lugar del que se hablaba.

**Herramienta `get_weather`.** Argumentos definidos con Pydantic (`fecha` en formato YYYY-MM-DD y `lugar`, por defecto Santa Cruz de Tenerife); el esquema JSON que recibe el modelo se genera de esa clase. Usa Open-Meteo, que no necesita clave. Como el tiempo cambia mucho entre zonas de la isla, acepta un municipio o el Teide (con coordenadas fijas, porque el buscador de lugares no lo encuentra). Errores tratados: formato de fecha, fecha pasada, más de 15 días, lugar no encontrado y fallo de red (con un reintento). Los errores no detienen la conversación: se devuelven al modelo, que los explica al usuario. Cada llamada se registra en `logs/tool_calls.jsonl` con hora, argumentos, resultado y duración.

**Interfaz.** Chat web con Gradio, con avatar de robot, ejemplos de preguntas, fuentes y herramientas visibles en cada respuesta.

## 4. Evaluación

12 preguntas fijas (`preguntas_evaluacion.json`): 7 sobre la guía (una en inglés), 2 del tiempo, 1 del tiempo con error esperado y 2 fuera de la guía.

| Métrica | Resultado |
|---|---|
| Recuperación correcta (sección esperada entre los 4 fragmentos) | _[completar]_ % |
| La respuesta cita la fuente | _[completar]_ % |
| Contiene las palabras clave esperadas | _[completar]_ % |
| Herramienta usada correctamente | _[completar]_ % |
| Reconoce cuando la guía no tiene la respuesta | _[completar]_ % |
| Tiempo medio de respuesta | _[completar]_ s |

**Comentario de resultados:** _[completar con lo observado en la sección 6 del notebook]_

## 5. Limitaciones

* Las métricas son automáticas y sencillas (búsqueda de palabras); no comprueban a fondo si cada frase es fiel a la guía.
* 12 preguntas son pocas para sacar conclusiones firmes.
* La memoria olvida todo lo anterior a los últimos 5 turnos.
* La previsión es diaria y de un único punto por lugar.
* La guía usada es un ejemplo con información general; los resultados cambiarán con la guía oficial.

## 6. Mejoras futuras

* Búsqueda híbrida (palabras clave + embeddings) para mejorar la recuperación.
* Resumir la conversación antigua en lugar de olvidarla.
* Respuestas en streaming y más herramientas (horarios de guaguas, mapas).
* Evaluación con más preguntas y revisión manual.
