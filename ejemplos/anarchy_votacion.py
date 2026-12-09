"""Un bot de Anarchy: contesta !ping, abre votaciones con botones y saluda al llegar a un chat.

Anarchy no es AltAmino: su API de bots es otra (zarpa.anarchy). El bot se crea en la app, en
Ajustes › Desarrolladores, sin webhook: así recibe sus eventos por consulta y no necesita servidor.

Necesita la variable de entorno ANARCHY_BOT_TOKEN (anb_...).
"""

import asyncio
import os

from zarpa.anarchy import AnarchyBot, AnarchyError, Button

bot = AnarchyBot(os.environ["ANARCHY_BOT_TOKEN"], cursor_file="cursor.txt")

#los votos de cada votación abierta: id del mensaje -> {uid: botón}
votaciones: dict[str, dict[str, str]] = {}


@bot.command("ping")
async def ping(event):
    await bot.send(event.thread_id, "pong", reply_to=event.message_id)


@bot.command("votar")
async def votar(event):
    pregunta = event.command.text or "¿Sí o no?"
    enviado = await bot.send(event.thread_id, pregunta, buttons=[Button("si", "Sí"), Button("no", "No")])
    votaciones[enviado.message_id] = {}


@bot.command("cerrar", staff_only=True)
async def cerrar(event):
    #se cierra respondiendo al mensaje de la votación
    votos = votaciones.pop(event.message.reply_message_id or "", None)
    if votos is None:
        await bot.send(event.thread_id, "Responde al mensaje de una votación.", reply_to=event.message_id)
        return
    si = sum(voto == "si" for voto in votos.values())
    resultado = f"Votación cerrada: {si} sí, {len(votos) - si} no."
    try:
        await bot.edit(event.thread_id, event.message.reply_message_id, content=resultado, remove_buttons=True)
    except AnarchyError as error:
        if error.error != "edit_window_closed":
            raise
        #pasados 15 minutos el texto ya no se edita: se quitan los botones y se manda aparte
        await bot.edit(event.thread_id, event.message.reply_message_id, remove_buttons=True)
        await bot.send(event.thread_id, resultado, reply_to=event.message.reply_message_id)


@bot.on("interaction")
async def voto(event):
    if event.message_id in votaciones and event.user:
        votaciones[event.message_id][event.user.uid] = event.button_id


@bot.on("thread.added")
async def saludo(event):
    await bot.send(event.thread_id, f"¡Hola, {event.thread_title or 'chat'}! Escribe !ping o !votar")


async def main():
    async with bot:
        await bot.run()


if __name__ == "__main__":
    asyncio.run(main())
