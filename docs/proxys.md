<a href="README.md"><img src="imagenes/zarpa.svg" width="48" align="right" alt="zarpa"></a>

<sub>📖 [Documentación](README.md) › Proxys</sub>

# Proxys

zarpa puede conectarse a través de un proxy HTTP, SOCKS4 o SOCKS5, tanto para las peticiones
como para el websocket.

## Uno

```python
from zarpa import AsyncClient
from zarpa.objects.args import ProxyConfig, ProxyType

proxy = ProxyConfig(host="1.2.3.4", port=1080, proxy_type=ProxyType.SOCKS5,
                    username="usuario", password="clave")
#o desde un enlace
proxy = ProxyConfig.from_url("socks5://usuario:clave@1.2.3.4:1080")

client = AsyncClient(deviceId="...", proxy=proxy)
```

`from_url` avisa con un `ValueError` si al enlace le falta el host o el puerto.

## Varios

Un `ProxyPool` elige uno al azar en cada conexión:

```python
from zarpa.objects.args import ProxyPool

grupo = ProxyPool()
grupo.add(ProxyConfig.from_url("socks5://1.2.3.4:1080"))
grupo.add(ProxyConfig.from_url("http://5.6.7.8:3128"))

client = AsyncClient(deviceId="...", proxy=grupo)
```

## Solo para una cosa

Con `usage` decides si un proxy sirve para las peticiones (`ProxyUsage.HTTP`), para el
websocket (`ProxyUsage.WS`) o para todo (`ProxyUsage.ALL`, por defecto):

```python
from zarpa.objects.args import ProxyUsage

ProxyConfig.from_url("http://5.6.7.8:3128", usage=ProxyUsage.HTTP)
```

## Cambiarlo después

```python
client.proxy = otro_proxy      #o client.set_proxy(otro_proxy); None lo quita
```

---

<div align="center">

[← Errores](errores.md) · [Índice](README.md) · [Registro →](registro.md)

</div>
