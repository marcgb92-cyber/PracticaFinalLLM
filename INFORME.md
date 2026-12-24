## 1. Objetivo

Crear un asistente turístico de Tenerife que responda con información de una guía, mantenga el contexto de la conversación y consulte la previsión del tiempo mediante una llamada a función. El código está en `tourbot.py` y se ejecuta desde `notebook.ipynb`; `app.py` ofrece además un chat web.

## 2. Diseño y decisiones técnicas

* **Modelo:** `gpt-4.1-mini` de OpenAI, con `temperature=0.2` para que se ciña a la guía, `top_p=1.0` y `max_tokens=600`. La API key se lee del fichero `.env`, que no se sube al repositorio.
* **Memoria:** se envían las últimas 5 preguntas y respuestas. Para buscar en la guía se usa también la pregunta anterior, así se entienden preguntas como «¿y dónde veo el atardecer allí?».
* **Interfaz web:** chat con Gradio (`app.py`). En la cabecera hay un robot en 3D (Three.js) que piensa mientras espera la respuesta y mueve la boca mientras la respuesta se escribe palabra a palabra. El robot 3D (`assets/robot3d.js`) lo he hecho con Claude, modelo Opus 5.5 de Anthropic.

## 3. Limitaciones

* Las métricas son automáticas y sencillas (búsqueda de palabras); no comprueban a fondo si cada frase es fiel a la guía.
* La evaluación del notebook tiene solo 9 preguntas, pocas para sacar conclusiones firmes.
* La memoria olvida todo lo anterior a los últimos 5 turnos.
* La previsión es diaria y de un único punto por lugar.

## 4. Mejoras futuras

* Búsqueda híbrida (palabras clave + embeddings) para mejorar la recuperación.
* Resumir la conversación antigua en lugar de olvidarla.
* Respuestas en streaming y más herramientas (horarios de autobuses, mapas).
* Evaluación con más preguntas y revisión manual.
