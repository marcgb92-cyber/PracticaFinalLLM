"""Interfaz web del TourBot. Ejecuta: python app.py  ->  http://127.0.0.1:7860"""

import base64

import gradio as gr

from tourbot import create_bot

bot = create_bot()


def text_of(content) -> str:
    """El contenido de un mensaje de Gradio puede ser texto o una lista de partes."""
    if isinstance(content, str):
        return content
    return " ".join(p.get("text", "") for p in content if isinstance(p, dict))


def respond(message: str, history: list) -> str:
    # La memoria de cada pestaña es el historial que guarda Gradio
    bot.history = [{"role": m["role"], "content": text_of(m["content"])} for m in history]
    result = bot.ask(message)
    reply = result["answer"]
    if result["sources"]:
        reply += "\n\n**Fuentes:** " + " · ".join(result["sources"])
    for t in result["tools"]:
        reply += f"\n\n🔧 get_weather({t['argumentos']}) → {'ok' if t['ok'] else t['error']}"
    return reply


# Oculta los botones de "volver a generar" y "deshacer" (Gradio no tiene opción para quitarlos)
CSS = ".message-buttons-left, .message-buttons-right, .message-buttons { display: none !important; }"

# Cabecera con el mismo robot del chat (va aparte del título para que la pestaña no muestre HTML)
robot = base64.b64encode(open("assets/robot.svg", "rb").read()).decode()
CABECERA = f"""
<div style="text-align:center">
  <h1><img src="data:image/svg+xml;base64,{robot}"
           style="height:48px; width:48px; display:inline-block; vertical-align:middle"> TourBot Tenerife</h1>
  <p>Robot guía de Tenerife</p>
</div>
"""

with gr.Blocks(title="Tenerife Bot") as demo:
    gr.HTML(CABECERA)
    gr.ChatInterface(
        respond,
        chatbot=gr.Chatbot(avatar_images=(None, "assets/robot.svg"), height=500, buttons=[]),
    )

demo.launch(css=CSS, favicon_path="assets/robot.svg")  # robot en la pestaña
