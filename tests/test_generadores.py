"""Las utilidades que no tocan la red: SID, dispositivo, firmas y base64."""

import unittest

from zarpa.utils.exceptions import DeprecatedFunction
from zarpa.utils.generators import Generator, WSIdGenerator


class PruebasGenerador(unittest.TestCase):
    def test_los_sid_de_altamino_no_se_descifran(self):
        #en AltAmino el sid es un token al azar: no lleva la cuenta dentro como en Amino
        for funcion in (Generator.decode_sid, Generator.sid_to_uid, Generator.sid_to_ip_address,
                        Generator.sid_to_created_time, Generator.sid_to_client_type):
            with self.subTest(funcion.__name__), self.assertRaises(DeprecatedFunction):
                funcion("token-al-azar")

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
