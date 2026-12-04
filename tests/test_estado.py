"""El estado compartido (client.state): diccionario seguro entre hilos o tareas, con caducidad por clave."""

import unittest
from unittest import mock

from zarpa.utils.state import AsyncSafeState, ThreadSafeState


class Reloj:
    def __init__(self):
        self.ahora = 1000.0

    def __call__(self):
        return self.ahora


class PruebasEstadoHilos(unittest.TestCase):
    def setUp(self):
        self.reloj = Reloj()
        parche = mock.patch("zarpa.utils.state.time", self.reloj)
        parche.start()
        self.addCleanup(parche.stop)

    def test_como_un_diccionario(self):
        e = ThreadSafeState({"a": 1})
        e["b"] = 2
        self.assertEqual(e.set("c", 3), 3)
        self.assertEqual((e["a"], e.get("b"), e.get("x", "nada")), (1, 2, "nada"))
        self.assertIn("c", e)
        self.assertEqual(len(e), 3)
        self.assertEqual(sorted(e), ["a", "b", "c"])
        self.assertEqual(sorted(e.keys()), ["a", "b", "c"])
        self.assertEqual(sorted(e.values()), [1, 2, 3])
        self.assertEqual(sorted(e.items()), [("a", 1), ("b", 2), ("c", 3)])
        del e["a"]
        self.assertEqual(e.pop("b"), 2)
        self.assertEqual(e.pop("b", "ya no"), "ya no")
        with self.assertRaises(KeyError):
            e.pop("b")
        with self.assertRaises(KeyError):
            e["b"]
        self.assertEqual(e, {"c": 3})
        self.assertEqual(e, ThreadSafeState({"c": 3}))
        self.assertNotEqual(e, 3)
        self.assertIn("ThreadSafeState", repr(e))
        self.assertTrue(e)
        e.clear()
        self.assertFalse(e)

    def test_setdefault_y_update(self):
        e = ThreadSafeState()
        self.assertEqual(e.setdefault("a", []), [])
        e.setdefault("a", ["otro"])
        self.assertEqual(e["a"], [])
        e.setdefault("t", 1, ttl=5)
        self.assertEqual(e.ttl_of("t"), 5)
        e.update({"x": 1}, y=2)
        e.update({"x": 3}, ttl=10)
        self.assertEqual(e.to_dict(), {"a": [], "t": 1, "x": 3, "y": 2})
        e.update(x=4)  #sin ttl: vuelve a ser permanente
        self.assertIsNone(e.ttl_of("x"))

    def test_caducidad(self):
        e = ThreadSafeState()
        e.set("corta", 1, ttl=5)
        e.set("larga", 2, ttl=50)
        e.set("fija", 3)
        self.assertEqual(e.ttl_of("corta"), 5)
        self.assertIsNone(e.ttl_of("fija"))
        self.reloj.ahora += 10
        self.assertEqual(e.ttl_of("corta"), 0.0)  #caducada pero aún sin limpiar
        self.assertNotIn("corta", e)
        self.assertEqual(e.get("corta", "caducó"), "caducó")
        self.assertEqual(len(e), 2)
        self.assertTrue(e.expire("fija", 1))
        self.assertFalse(e.expire("no-existe", 1))
        self.assertTrue(e.persist("fija"))
        self.assertFalse(e.persist("fija"))
        e.set("larga", 2)  #volver a guardarla sin ttl la hace permanente
        self.reloj.ahora += 100
        self.assertEqual(e.to_dict(), {"larga": 2, "fija": 3})


class PruebasEstadoTareas(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.reloj = Reloj()
        parche = mock.patch("zarpa.utils.state.time", self.reloj)
        parche.start()
        self.addCleanup(parche.stop)

    async def test_como_un_diccionario(self):
        e = AsyncSafeState({"a": 1})
        self.assertEqual(await e.set("b", 2), 2)
        self.assertEqual((await e.get("a"), await e.get("x", "nada")), (1, "nada"))
        self.assertTrue(await e.contains("b"))
        self.assertEqual(await e.length(), 2)
        self.assertEqual(sorted(await e.keys()), ["a", "b"])
        self.assertEqual(sorted(await e.values()), [1, 2])
        self.assertEqual(sorted(await e.items()), [("a", 1), ("b", 2)])
        self.assertEqual(sorted([k async for k in e]), ["a", "b"])
        await e.delete("a")
        await e.delete("a")  #borrar lo que no está no falla
        self.assertEqual(await e.pop("b"), 2)
        self.assertEqual(await e.pop("b", "ya no"), "ya no")
        with self.assertRaises(KeyError):
            await e.pop("b")
        self.assertIn("AsyncSafeState", repr(e))
        await e.set("c", 3)
        await e.clear()
        self.assertEqual(await e.to_dict(), {})

    async def test_setdefault_update_y_caducidad(self):
        e = AsyncSafeState()
        self.assertEqual(await e.setdefault("a", 1), 1)
        self.assertEqual(await e.setdefault("a", 2), 1)
        await e.setdefault("t", 1, ttl=5)
        await e.update({"x": 1}, ttl=5, y=2)
        await e.update(y=3)
        self.assertEqual(await e.ttl_of("x"), 5)
        self.assertIsNone(await e.ttl_of("y"))
        await e.set("p", 1, ttl=5)
        await e.set("p", 1)
        self.assertIsNone(await e.ttl_of("p"))
        self.reloj.ahora += 10
        self.assertEqual(await e.ttl_of("x"), 0.0)
        self.assertFalse(await e.contains("x"))
        self.assertEqual(await e.get("t", "caducó"), "caducó")
        self.assertEqual(await e.to_dict(), {"a": 1, "y": 3, "p": 1})
        self.assertTrue(await e.expire("a", 1))
        self.assertFalse(await e.expire("x", 1))
        self.assertTrue(await e.persist("a"))
        self.assertFalse(await e.persist("a"))


if __name__ == "__main__":
    unittest.main()
