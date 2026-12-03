"""Los mensajes de chat (resp.Message)."""

import unittest

from zarpa.objects.resp import Message


class PruebasMensaje(unittest.TestCase):
    def test_el_mensaje_enviado_trae_su_id(self):
        #así contesta AltAmino a POST /chat/thread/{id}/message: el mensaje va dentro de «message»
        mensaje = Message({"message": {"messageId": "m1", "content": "hola", "threadId": "c1"},
                           "api:statuscode": 0})
        self.assertEqual((mensaje.messageId, mensaje.content, mensaje.chatId), ("m1", "hola", "c1"))
        self.assertEqual(mensaje.api_statuscode, 0)

    def test_el_mensaje_del_historial(self):
        mensaje = Message({"messageId": "m2", "type": 100, "author": {"uid": "u1"}})
        self.assertEqual((mensaje.messageId, mensaje.type, mensaje.author.userId), ("m2", 100, "u1"))

    def test_sin_datos(self):
        self.assertIsNone(Message({}).messageId)


if __name__ == "__main__":
    unittest.main()
