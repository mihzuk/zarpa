"""zarpa.anarchy: la API de bots de Anarchy, con un servidor falso (httpx.MockTransport), sin red."""

import json
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

import httpx

from zarpa.anarchy import (
    AnarchyBot, AnarchyError, Author, Button, Command, Embed, EmbedField, Event, Me, Message, image_type, sign_webhook,
    verify_webhook,
)

PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 10
BASE = "https://api.anarchyapps.org/bot-api/v1"

MENSAJE = {
    "type": "message", "threadId": "48213", "ndcId": 12, "trigger": "command",
    "message": {"messageId": "90210", "content": "!play lofi", "createdTime": "t", "mentions": ["u2"],
                "replyMessageId": "90200", "author": {"uid": "u1", "nickname": "Ana", "role": 101, "level": 7}},
    "command": {"name": "play", "args": ["lofi"], "text": "lofi"},
    "eventId": "e1", "eventTime": "t", "botId": "b1",
}
TOQUE = {"type": "interaction", "threadId": "48213", "ndcId": 12, "messageId": "90211", "buttonId": "si", "label": "Sí",
         "user": {"uid": "u1", "nickname": "Ana"}, "eventId": "e2", "eventTime": "t", "botId": "b1"}
ENVIADO = {"message": {"messageId": "90211", "threadId": "48213", "uid": "b", "type": 0, "content": "hola", "createdTime": "t",
                       "extensions": {"bot": {"id": "b1", "buttons": [{"id": "si", "label": "Sí"}]}, "editedTime": "t2"}}}
YO = {"bot": {"botId": "b1", "uid": "u", "name": "Bigotes", "kind": "developer", "eventsMode": "polling", "commandPrefix": "!",
              "ndcId": None, "readAllMessages": False, "statusText": None, "icon": None, "webhookUrl": None},
      "threadIds": ["48213"], "threadList": [{"threadId": "48213", "ndcId": 12, "title": "General", "icon": None, "addedTime": "t"}],
      "webhook": None}


def respuesta(estado=200, datos=None, cabeceras=None, crudo=None):
    if crudo is not None:
        return httpx.Response(estado, content=crudo, headers=cabeceras)
    return httpx.Response(estado, json={} if datos is None else datos, headers=cabeceras)


class Servidor:
    """Contesta en orden lo que tiene en cola y apunta cada petición."""

    def __init__(self, *respuestas):
        self.cola = list(respuestas)
        self.pedidos: list[httpx.Request] = []

    def __call__(self, pedido):
        self.pedidos.append(pedido)
        siguiente = self.cola.pop(0)
        if isinstance(siguiente, Exception):
            raise siguiente
        return siguiente

    def cuerpo(self, i=-1):
        return json.loads(self.pedidos[i].content)


def nuevo(*respuestas, **opciones):
    servidor = Servidor(*respuestas)
    bot = AnarchyBot("anb_x", transport=httpx.MockTransport(servidor), **opciones)
    esperas: list[float] = []

    async def dormir(segundos):
        esperas.append(segundos)

    bot._sleep = dormir
    return bot, servidor, esperas


class PruebasObjetos(unittest.TestCase):
    def test_evento_de_mensaje(self):
        ev = Event.from_dict(MENSAJE)
        self.assertEqual((ev.type, ev.thread_id, ev.ndc_id, ev.trigger, ev.message_id), ("message", "48213", 12, "command", "90210"))
        self.assertEqual(ev.command, Command("play", ["lofi"], "lofi"))
        self.assertEqual(ev.author, Author("u1", "Ana", 101, 7))
        self.assertTrue(ev.author.is_staff)
        self.assertEqual((ev.message.reply_message_id, ev.message.mentions, ev.message.own), ("90200", ["u2"], False))

    def test_evento_de_boton_y_otros(self):
        ev = Event.from_dict(TOQUE)
        self.assertEqual((ev.button_id, ev.label, ev.user.nickname, ev.author, ev.command), ("si", "Sí", "Ana", None, None))
        sala = Event.from_dict({"type": "room.join", "speaker": True, "user": {"uid": "u"}})
        self.assertTrue(sala.speaker)
        self.assertEqual(Event.from_dict({"type": "room.kicked", "retryAfter": 1800}).retry_after, 1800)
        self.assertEqual(Event.from_dict({"type": "thread.added", "thread": {"title": "General"}}).thread_title, "General")
        raro = Event.from_dict("no es un dict")
        self.assertEqual((raro.type, raro.speaker, raro.ndc_id), ("", None, None))
        #un rol que no es un número (o es un booleano) no cuenta
        self.assertFalse(Author.from_dict({"role": True}).is_staff)

    def test_mensaje_enviado(self):
        msj = Message.from_dict(ENVIADO["message"])
        self.assertTrue(msj.own)
        self.assertEqual((msj.buttons, msj.edited_time, msj.author), ([Button("si", "Sí")], "t2", None))
        leido = Message.from_dict({"messageId": "1", "own": False, "buttons": [{"id": "a", "label": "A"}, "x"]}, "9")
        self.assertEqual((leido.thread_id, leido.own, leido.buttons), ("9", False, [Button("a", "A")]))

    def test_me(self):
        yo = Me.from_dict(YO)
        self.assertEqual((yo.bot.name, yo.bot.kind, yo.thread_ids, yo.threads[0].title, yo.webhook), ("Bigotes", "developer", ["48213"], "General", None))
        self.assertEqual(Me.from_dict({"webhook": {"paused": False}}).webhook, {"paused": False})

    def test_embed(self):
        embed = Embed(title="T", description="D", url="https://x", color="#5865F2", author="DJ", footer="pie",
                      fields=[EmbedField("Puntos", "12", inline=True), EmbedField("Racha", "3")], image="https://img")
        self.assertEqual(embed.to_dict(), {
            "title": "T", "description": "D", "url": "https://x", "color": "#5865F2", "author": {"name": "DJ"},
            "footer": {"text": "pie"}, "fields": [{"name": "Puntos", "value": "12", "inline": True}, {"name": "Racha", "value": "3"}],
            "image": "https://img"})
        self.assertEqual(Embed().to_dict(), {})
        with self.assertRaises(ValueError):
            Embed(image=PNG).to_dict()


class PruebasWebhook(unittest.TestCase):
    CUERPO = json.dumps(TOQUE).encode()

    def cabeceras(self, firma=None, marca=1000):
        return {"X-Anarchy-Bot-Timestamp": str(marca), "X-Anarchy-Bot-Signature": firma or sign_webhook(self.CUERPO, "s", marca)}

    def test_valido(self):
        ev = verify_webhook(self.CUERPO, self.cabeceras(), "s", now=1100)
        self.assertEqual(ev.event_id, "e2")
        self.assertIsNotNone(verify_webhook(self.CUERPO.decode(), self.cabeceras(), "s", now=1100))

    def test_invalidos(self):
        self.assertIsNone(verify_webhook(self.CUERPO, {}, "s", now=1000))
        self.assertIsNone(verify_webhook(self.CUERPO, self.cabeceras(firma="sha256=x"), "s", now=1000))
        self.assertIsNone(verify_webhook(self.CUERPO, self.cabeceras(), "s", now=2000))
        self.assertIsNone(verify_webhook(self.CUERPO, self.cabeceras(), "otro", now=1000))
        self.assertIsNone(verify_webhook(self.CUERPO, self.cabeceras(firma="v1=corta"), "s", now=1000))
        self.assertIsNone(verify_webhook(b"no json", {"x-anarchy-bot-timestamp": "1000", "x-anarchy-bot-signature": sign_webhook(b"no json", "s", 1000)}, "s", now=1000))
        #sin now, la hora de verdad: una firma de 1970 no vale
        self.assertIsNone(verify_webhook(self.CUERPO, self.cabeceras(), "s"))
        self.assertIsNotNone(verify_webhook(self.CUERPO, self.cabeceras(marca=int(time.time())), "s"))


class PruebasImagenes(unittest.TestCase):
    def test_tipos(self):
        self.assertEqual(image_type(PNG), "image/png")
        self.assertEqual(image_type(b"\xff\xd8\xff\xe0"), "image/jpeg")
        self.assertEqual(image_type(b"GIF89a..."), "image/gif")
        self.assertEqual(image_type(b"RIFF\x00\x00\x00\x00WEBPVP8"), "image/webp")
        with self.assertRaises(ValueError):
            image_type(b"%PDF")


class PruebasPeticiones(unittest.IsolatedAsyncioTestCase):
    async def test_token_vacio(self):
        with self.assertRaises(ValueError):
            AnarchyBot("")

    async def test_me_y_autenticacion(self):
        bot, servidor, _ = nuevo(respuesta(datos=YO))
        async with bot:
            yo = await bot.me()
        self.assertEqual(yo.bot.bot_id, "b1")
        pedido = servidor.pedidos[0]
        self.assertEqual((pedido.method, str(pedido.url)), ("GET", f"{BASE}/me"))
        self.assertEqual(pedido.headers["authorization"], "Bot anb_x")

    async def test_lecturas(self):
        bot, servidor, _ = nuevo(
            respuesta(datos={"thread": {"threadId": "48213", "title": "General"}}),
            respuesta(datos={"message": MENSAJE["message"] | {"own": False}}),
            respuesta(datos={"roomList": [{"threadId": "7", "title": "Música", "channelType": "voice", "participantCount": 4, "joined": False}]}),
            respuesta(datos={"url": "wss://x", "token": "jwt", "identity": "bot:1"}),
            respuesta(datos={}),
        )
        self.assertEqual((await bot.thread("48213")).title, "General")
        msj = await bot.message("48213", "90210")
        self.assertEqual((msj.thread_id, msj.author.nickname), ("48213", "Ana"))
        self.assertEqual((await bot.live_rooms())[0].participant_count, 4)
        self.assertEqual((await bot.join_room("7")).token, "jwt")
        await bot.leave_room("7")
        self.assertEqual([p.url.path for p in servidor.pedidos], [
            "/bot-api/v1/threads/48213", "/bot-api/v1/threads/48213/messages/90210", "/bot-api/v1/live-rooms",
            "/bot-api/v1/live-rooms/7/join", "/bot-api/v1/live-rooms/7/leave"])

    async def test_mandar_texto_con_botones(self):
        bot, servidor, _ = nuevo(respuesta(datos=ENVIADO), respuesta(datos=ENVIADO))
        msj = await bot.send("48213", "¿Seguimos?", buttons=[Button("si", "Sí"), {"id": "no", "label": "No"}], reply_to="90210")
        self.assertEqual(msj.message_id, "90211")
        self.assertEqual(servidor.cuerpo(), {"content": "¿Seguimos?", "buttons": [{"id": "si", "label": "Sí"}, {"id": "no", "label": "No"}], "replyMessageId": "90210"})
        self.assertEqual(len(servidor.pedidos[0].headers["idempotency-key"]), 32)
        await bot.send("48213", "hola", idempotency_key="pedido-42")
        self.assertEqual(servidor.cuerpo(), {"content": "hola"})
        self.assertEqual(servidor.pedidos[1].headers["idempotency-key"], "pedido-42")

    async def test_fotos_y_embeds(self):
        media = respuesta(datos={"media": {"url": "https://m/1.webp"}})
        bot, servidor, _ = nuevo(media, respuesta(datos=ENVIADO), respuesta(datos=ENVIADO), media, respuesta(datos=ENVIADO), respuesta(datos=ENVIADO))
        await bot.send_photo("48213", PNG, reply_to="1")
        self.assertEqual(servidor.pedidos[0].headers["content-type"], "image/png")
        self.assertEqual(servidor.pedidos[0].content, PNG)
        self.assertEqual(servidor.cuerpo(1), {"image": "https://m/1.webp", "replyMessageId": "1"})
        await bot.send_photo("48213", "https://m/2.webp")
        self.assertEqual(servidor.cuerpo(2), {"image": "https://m/2.webp"})
        await bot.send_embed("48213", Embed(title="Partida", image=PNG), content="Resultado:", buttons=[Button("otra", "Otra")], reply_to="5")
        self.assertEqual(servidor.cuerpo(4), {"embed": {"title": "Partida", "image": "https://m/1.webp"}, "content": "Resultado:",
                                               "buttons": [{"id": "otra", "label": "Otra"}], "replyMessageId": "5"})
        await bot.send_embed("48213", Embed(description="solo"))
        self.assertEqual(servidor.cuerpo(5), {"embed": {"description": "solo"}})

    async def test_editar_y_borrar(self):
        bot, servidor, _ = nuevo(respuesta(datos=ENVIADO), respuesta(datos=ENVIADO), respuesta(datos=ENVIADO), respuesta(datos={}))
        await bot.edit("48213", "90211", content="Cerrada", remove_buttons=True)
        self.assertEqual(servidor.cuerpo(0), {"content": "Cerrada", "removeButtons": True})
        await bot.edit("48213", "90211", remove_buttons=["si"])
        self.assertEqual(servidor.cuerpo(1), {"removeButtons": ["si"]})
        await bot.edit("48213", "90211", content="x", remove_buttons=False)
        self.assertEqual(servidor.cuerpo(2), {"content": "x"})
        with self.assertRaises(ValueError):
            await bot.edit("48213", "90211")
        await bot.delete("48213", "90211")
        self.assertEqual(servidor.pedidos[3].method, "DELETE")

    async def test_perfil(self):
        perfil = {"bot": YO["bot"], "profile": {"bio": "hola"}}
        bot, servidor, _ = nuevo(*[respuesta(datos=perfil) for _ in range(6)])
        await bot.update_profile(status="Jugando", command_prefix="!", accent_color="#5865F2")
        self.assertEqual(servidor.cuerpo(0), {"status": "Jugando", "commandPrefix": "!", "accentColor": "#5865F2"})
        with self.assertRaises(TypeError):
            await bot.update_profile(color="#fff")
        self.assertEqual(await bot.get_profile(), {"bio": "hola"})
        self.assertEqual(servidor.cuerpo(1), {})
        await bot.set_icon(PNG)
        await bot.set_cover(PNG)
        await bot.remove_cover()
        self.assertEqual(servidor.cuerpo(4), {"cover": None})
        await bot.add_gallery_image(PNG)
        self.assertEqual([(p.method, p.url.path[len("/bot-api/v1"):]) for p in servidor.pedidos], [
            ("PATCH", "/me"), ("PATCH", "/me"), ("PUT", "/me/icon"), ("PUT", "/me/cover"), ("PATCH", "/me"), ("POST", "/me/gallery")])

    async def test_webhook_desde_la_api(self):
        bot, servidor, _ = nuevo(respuesta(datos={"event": {"type": "ping"}, "delivery": {"ok": True}}),
                                 respuesta(datos={"failureList": [{"eventId": "e"}]}), respuesta(datos={}))
        self.assertTrue((await bot.test_event())["delivery"]["ok"])
        self.assertEqual(await bot.webhook_failures(5), [{"eventId": "e"}])
        self.assertEqual(servidor.pedidos[1].url.params["limit"], "5")
        self.assertEqual(await bot.webhook_failures(), [])

    async def test_errores(self):
        error = {"anarchy:statuscode": 3210, "anarchy:message": "The bot is not in this chat", "anarchy:error": "not_in_chat"}
        bot, _, esperas = nuevo(respuesta(403, error))
        with self.assertRaises(AnarchyError) as caso:
            await bot.send("1", "hola")
        exc = caso.exception
        self.assertEqual((exc.status, exc.error, exc.code, exc.data["anarchy:error"]), (403, "not_in_chat", 3210, "not_in_chat"))
        self.assertEqual(esperas, [])

    async def test_reintenta_429_y_503_con_la_misma_clave(self):
        cupo = {"anarchy:error": "rate_limited", "anarchy:message": "Too many requests"}
        bot, servidor, esperas = nuevo(respuesta(429, cupo, {"Retry-After": "3", "X-RateLimit-Rule": "bot-send"}),
                                       respuesta(503, crudo=b"<html>"), respuesta(datos=ENVIADO))
        await bot.send("1", "hola")
        self.assertEqual(esperas, [3.0, 1])
        claves = {p.headers["idempotency-key"] for p in servidor.pedidos}
        self.assertEqual(len(claves), 1)

    async def test_se_rinde_y_dice_la_regla(self):
        cupo = {"anarchy:error": "rate_limited", "anarchy:message": "Too many requests"}
        bot, _, esperas = nuevo(*[respuesta(429, cupo, {"Retry-After": "x", "X-RateLimit-Rule": "bot-read"}) for _ in range(2)], max_retries=1)
        with self.assertRaises(AnarchyError) as caso:
            await bot.me()
        self.assertEqual((caso.exception.rule, caso.exception.retry_after), ("bot-read", None))
        self.assertEqual(esperas, [1])

    async def test_red(self):
        bot, _, esperas = nuevo(httpx.ConnectError("sin red"), respuesta(datos=YO))
        await bot.me()
        self.assertEqual(esperas, [1])
        bot, _, _ = nuevo(httpx.ConnectError(""), max_retries=0)
        with self.assertRaises(AnarchyError) as caso:
            await bot.me()
        self.assertEqual((caso.exception.status, caso.exception.error, caso.exception.message), (0, "network", "ConnectError"))

    async def test_respuestas_raras(self):
        bot, _, _ = nuevo(respuesta(crudo=b""), respuesta(crudo=b"[1, 2]"), respuesta(500, crudo=b"oops"))
        self.assertEqual((await bot.me()).thread_ids, [])
        self.assertEqual((await bot.me()).thread_ids, [])
        with self.assertRaises(AnarchyError) as caso:
            await bot.me()
        self.assertEqual((caso.exception.error, caso.exception.message), ("unknown", "oops"))


class PruebasEventos(unittest.IsolatedAsyncioTestCase):
    async def test_consulta_con_cursor_y_parametros(self):
        with tempfile.TemporaryDirectory() as carpeta:
            archivo = Path(carpeta) / "cursor.txt"
            archivo.write_text("17", encoding="utf-8")
            bot, servidor, esperas = nuevo(respuesta(datos={"eventList": [MENSAJE, TOQUE], "cursor": "19", "missed": True}),
                                           respuesta(datos={"eventList": [], "cursor": "19"}), cursor_file=archivo)
            vistos = []

            async def dormir(segundos):
                #la segunda página llega vacía: en la pausa se para
                bot.stop()

            bot._sleep = dormir
            async for ev in bot.events(wait=0, limit=10, types=["message", "interaction"]):
                vistos.append(ev.type)
                if len(vistos) == 2:
                    #el cursor se mueve después de manejar la página
                    self.assertEqual(bot.cursor, "17")
            self.assertEqual(vistos, ["message", "interaction"])
            self.assertEqual(archivo.read_text(encoding="utf-8"), "19")
            self.assertEqual(dict(servidor.pedidos[0].url.params), {"wait": "0", "after": "17", "limit": "10", "types": "message,interaction"})
            self.assertEqual(servidor.pedidos[1].url.params["after"], "19")

    async def test_vacia_espera_y_para(self):
        bot, servidor, esperas = nuevo(respuesta(datos={"eventList": [], "cursor": "0"}), respuesta(datos={"eventList": [], "cursor": "0"}))

        async def dormir(segundos):
            esperas.append(segundos)
            if len(esperas) == 2:
                bot.stop()

        bot._sleep = dormir
        async for _ in bot.events(after="0"):
            pass
        self.assertEqual(len(servidor.pedidos), 2)
        self.assertTrue(all(1 <= s < 2 for s in esperas))

    async def test_errores_de_la_consulta(self):
        malo = {"anarchy:error": "invalid_cursor", "anarchy:message": "ahead"}
        bot, servidor, esperas = nuevo(respuesta(400, malo), respuesta(500, {"anarchy:error": "internal"}),
                                       respuesta(datos={"eventList": [TOQUE], "cursor": "1"}), respuesta(401, {"anarchy:error": "invalid_token"}))
        bot.cursor = "99"
        vistos = []
        with self.assertRaises(AnarchyError) as caso:
            async for ev in bot.events():
                vistos.append(ev.event_id)
        self.assertEqual(caso.exception.error, "invalid_token")
        self.assertEqual(vistos, ["e2"])
        self.assertNotIn("after", servidor.pedidos[1].url.params)
        self.assertEqual(esperas, [5])

    async def test_sin_cursor_en_el_archivo(self):
        with tempfile.TemporaryDirectory() as carpeta:
            archivo = Path(carpeta) / "cursor.txt"
            archivo.write_text("", encoding="utf-8")
            bot, servidor, _ = nuevo(respuesta(datos={"eventList": [TOQUE]}), cursor_file=archivo)
            async for _ in bot.events():
                bot.stop()
            self.assertNotIn("after", servidor.pedidos[0].url.params)
            self.assertEqual(archivo.read_text(encoding="utf-8"), "")


class PruebasManejadores(unittest.IsolatedAsyncioTestCase):
    async def test_comandos_y_manejadores(self):
        bot, _, _ = nuevo()
        hechos = []

        @bot.command("play", "PON")
        async def poner(ev):
            hechos.append(("play", ev.command.text))

        @bot.command("anuncio", staff_only=True)
        async def anuncio(ev):
            hechos.append(("anuncio", ev.author.nickname))

        @bot.on("interaction")
        async def toque(ev):
            hechos.append(("toque", ev.button_id))

        @bot.on()
        async def todo(ev):
            hechos.append(("todo", ev.type))

        @bot.on("interaction")
        async def rompe(ev):
            raise RuntimeError("falla")

        with mock.patch("zarpa.anarchy.bot.log") as registro:
            await bot.dispatch(Event.from_dict(MENSAJE))
            await bot.dispatch(Event.from_dict(TOQUE))
            await bot.dispatch(Event.from_dict(MENSAJE | {"command": {"name": "pon", "text": "x"}}))
            await bot.dispatch(Event.from_dict(MENSAJE | {"command": {"name": "anuncio", "text": ""}}))
            sin_rol = MENSAJE | {"message": MENSAJE["message"] | {"author": {"uid": "u", "role": None}}, "command": {"name": "anuncio"}}
            await bot.dispatch(Event.from_dict(sin_rol))
            await bot.dispatch(Event.from_dict(MENSAJE | {"type": "message.edited"}))
            await bot.dispatch(Event.from_dict(MENSAJE | {"command": {"name": "otro"}}))
        self.assertEqual(hechos, [
            ("todo", "message"), ("play", "lofi"), ("toque", "si"), ("todo", "interaction"), ("todo", "message"), ("play", "x"),
            ("todo", "message"), ("anuncio", "Ana"), ("todo", "message"), ("todo", "message.edited"), ("todo", "message")])
        registro.error.assert_called_once()
        self.assertIn("rompe", registro.error.call_args.args[0])

    async def test_run(self):
        bot, _, _ = nuevo(respuesta(datos=YO), respuesta(datos={"eventList": [MENSAJE], "cursor": "1"}))
        hechos = []

        @bot.command("play")
        async def poner(ev):
            hechos.append(ev.message_id)
            bot.stop()

        await bot.run(wait=0)
        self.assertEqual((hechos, bot.info.bot.name, bot.cursor), (["90210"], "Bigotes", "1"))

    async def test_run_con_webhook(self):
        bot, _, _ = nuevo(respuesta(datos={"bot": {"eventsMode": "webhook"}}))
        with self.assertRaises(AnarchyError) as caso:
            await bot.run()
        self.assertEqual(caso.exception.error, "webhook_mode")


if __name__ == "__main__":
    unittest.main()
