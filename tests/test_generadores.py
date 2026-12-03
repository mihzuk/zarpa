"""Las utilidades que no tocan la red: SID, dispositivo, firmas y base64."""

import base64
import json
import unittest

from zarpabot.utils.generators import Generator, WSIdGenerator


def sid_de_prueba(datos: dict) -> str:
    """Un SID con la forma de los de AltAmino: 1 byte, el JSON y 20 bytes de firma, en base64 sin relleno."""
    crudo = b"\x02" + json.dumps(datos).encode() + b"\x00" * 20
    return base64.urlsafe_b64encode(crudo).decode().rstrip("=")


class PruebasGenerador(unittest.TestCase):
    def test_datos_del_sid(self):
        sid = sid_de_prueba({"2": "uid-1", "4": "1.2.3.4", "5": 1700000000, "6": 100})
        self.assertEqual(Generator.sid_to_uid(sid), "uid-1")
        self.assertEqual(Generator.sid_to_ip_address(sid), "1.2.3.4")
        self.assertEqual(Generator.sid_to_created_time(sid), 1700000000)
        self.assertEqual(Generator.sid_to_client_type(sid), 100)

    def test_device_id_es_estable_con_los_mismos_datos(self):
        uno = Generator.gen_deviceId(b"x" * 20)
        self.assertEqual(uno, Generator.gen_deviceId(b"x" * 20))
        self.assertEqual(len(uno), 82)
        self.assertEqual(uno, uno.upper())
        self.assertNotEqual(Generator.gen_deviceId(), Generator.gen_deviceId())
        #actualizar un device id conserva su parte de datos
        self.assertEqual(Generator.update_deviceId(uno), uno)

    def test_firma_igual_para_lo_mismo(self):
        self.assertEqual(Generator.signature("hola"), Generator.signature(b"hola"))
        self.assertNotEqual(Generator.signature("hola"), Generator.signature("adiós"))
        self.assertEqual(Generator.signature({"a": 1}), Generator.signature({"a": 1}))

    def test_base64_ida_y_vuelta(self):
        self.assertEqual(Generator.b64_to_bytes(Generator.bytes_to_b64(b"miau")), "miau")

    def test_ids_del_websocket_no_se_repiten(self):
        ids = WSIdGenerator()
        self.assertNotEqual(ids.next(), ids.next())


if __name__ == "__main__":
    unittest.main()
