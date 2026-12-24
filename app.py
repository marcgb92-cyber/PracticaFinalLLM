"""Interfaz web del TourBot. Ejecuta: python app.py  ->  http://127.0.0.1:7860"""

import base64
import time

import gradio as gr

from tourbot import create_bot

bot = create_bot()


def text_of(content) -> str:
    """El contenido de un mensaje de Gradio puede ser texto o una lista de partes."""
    if isinstance(content, str):
        return content
    return " ".join(p.get("text", "") for p in content if isinstance(p, dict))


def respond(message: str, history: list):
    bot.history = [{"role": m["role"], "content": text_of(m["content"])} for m in history]
    result = bot.ask(message)
    reply = result["answer"]
    if result["sources"]:
        reply += "\n\n**Fuentes:** " + " · ".join(result["sources"])
    for t in result["tools"]:
        reply += f"\n\n🔧 get_weather({t['argumentos']}) → {'ok' if t['ok'] else t['error']}"

    texto = ""
    for palabra in reply.split(" "):
        texto += palabra + " "
        time.sleep(0.03)
        yield texto


CSS = """
.message-buttons-left, .message-buttons-right, .message-buttons { display: none !important; }
#robot3d { width: 210px; height: 220px; margin: 0 auto; position: relative; }
#robot3d canvas { position: absolute; inset: 0; }
#robot3d.on img { display: none; }
"""

HEAD = (
    '<script src="https://cdn.jsdelivr.net/npm/three@0.149.0/build/three.min.js"></script>\n'
    "<script>" + open("assets/robot3d.js", encoding="utf-8").read() + "</script>"
)

robot = base64.b64encode(open("assets/robot.svg", "rb").read()).decode()
CABECERA = f"""
<div style="text-align:center">
  <div id="robot3d">
    <img src="data:image/svg+xml;base64,{robot}" style="width:140px; height:140px; margin-top:50px">
  </div>
  <h1>TourBot Tenerife</h1>
  <p>Robot guía de Tenerife</p>
</div>
"""

with gr.Blocks(title="Tenerife Bot") as demo:
    gr.HTML(CABECERA)
    gr.ChatInterface(
        respond,
        chatbot=gr.Chatbot(avatar_images=(None, "assets/robot.svg"), height=500, buttons=[]),
    )

demo.launch(css=CSS, head=HEAD, favicon_path="assets/robot.svg")
