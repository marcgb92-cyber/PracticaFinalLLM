"""Interfaz web del TourBot. Ejecuta: python app.py  ->  http://127.0.0.1:7860"""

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

gr.ChatInterface(
    respond,
    title="🤖 TourBot Tenerife",
    description="Robot guía de Tenerife",
    chatbot=gr.Chatbot(avatar_images=(None, "assets/robot.svg"), height=500, buttons=[]),
).launch(css=CSS)
