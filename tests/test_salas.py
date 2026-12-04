"""La sala de proyección: lo que se manda por el websocket, con los valores de la app de AltAmino."""

import unittest

from zarpa.objects.args import LiveJoinRoles, PlaylistItemTypes, PlaylistStatus
from zarpa.ws._async.actions import SocketActions as AccionesAsync
from zarpa.ws.actions import SocketActions as Acciones


class Ids:
    def next(self):
        return "id"


def acciones():
    enviados = []
    objeto = object.__new__(AccionesAsync)
    objeto.userId = "yo"
    objeto._id_gen = Ids()

    async def enviar(req_t, **datos):
        enviados.append((req_t, datos["o"]))
    objeto.ws_send = enviar
    return objeto, enviados


class PruebasSalaDeProyeccion(unittest.IsolatedAsyncioTestCase):
    async def test_la_pausa_es_3_como_en_la_app(self):
        sala, enviados = acciones()
        await sala.set_screening_playlist("c1", 302, [("abc", "Canción")], playing=False)
        await sala.set_screening_playlist("c1", 302, [("abc", "Canción")])
        self.assertEqual([o["playlist"]["currentItemStatus"] for _, o in enviados], [PlaylistStatus.PAUSED, PlaylistStatus.PLAYING])
        self.assertEqual((PlaylistStatus.PAUSED, PlaylistStatus.PLAYING), (3, 2))

    async def test_elementos_con_duracion_y_miniatura(self):
        sala, enviados = acciones()
        await sala.set_screening_playlist("c1", 302, [("abc", "Uno"), ("def", "Dos", 215, "https://img/def.jpg")], index=1)
        t, o = enviados[0]
        uno, dos = o["playlist"]["items"]
        self.assertEqual((t, o["playlist"]["currentItemIndex"], o["ndcId"]), (120, 1, 302))
        self.assertEqual((uno["url"], uno["duration"], uno["type"]), ("ytv://abc", 0.0, PlaylistItemTypes.YOUTUBE))
        self.assertNotIn("thumbnailUrl", uno)
        self.assertEqual((dos["duration"], dos["thumbnailUrl"]), (215.0, "https://img/def.jpg"))
        self.assertEqual(dos["mediaList"], [[103, "ytv://def", "Dos", None, None, {"fileName": "Dos"}]])

    async def test_salir_deja_el_canal_como_la_app(self):
        sala, enviados = acciones()
        await sala.leave_live_chat("c1", 302)
        self.assertEqual(enviados, [(103, {"ndcId": 302, "threadId": "c1", "id": "id"})])

    async def test_abrir_es_presentador_de_proyeccion(self):
        sala, enviados = acciones()
        await sala.start_screening_room("c1", 302)
        self.assertEqual([t for t, _ in enviados], [112, 108])
        self.assertEqual((enviados[0][1]["joinRole"], enviados[1][1]["channelType"]), (LiveJoinRoles.PRESENTER, 5))

    def test_el_sincrono_manda_lo_mismo(self):
        enviados = []
        objeto = object.__new__(Acciones)
        objeto.userId = "yo"
        objeto._id_gen = Ids()
        objeto.ws_send = lambda req_t, **datos: enviados.append((req_t, datos["o"]))
        objeto.set_screening_playlist("c1", 302, [("abc", "Uno", 10)], playing=False)
        objeto.leave_live_chat("c1", 302)
        self.assertEqual(enviados[0][1]["playlist"]["currentItemStatus"], 3)
        self.assertEqual(enviados[0][1]["playlist"]["items"][0]["duration"], 10.0)
        self.assertEqual(enviados[1][0], 103)


if __name__ == "__main__":
    unittest.main()
