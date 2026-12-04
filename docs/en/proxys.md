<a href="README.md"><img src="../imagenes/zarpa.svg" width="48" align="right" alt="zarpa"></a>

<sub>📖 [Documentation](README.md) › Proxies</sub>

# Proxies

zarpa can connect through an HTTP, SOCKS4 or SOCKS5 proxy, both for the requests and for the
websocket.

## One

```python
from zarpa import AsyncClient
from zarpa.objects.args import ProxyConfig, ProxyType

proxy = ProxyConfig(host="1.2.3.4", port=1080, proxy_type=ProxyType.SOCKS5,
                    username="user", password="password")
#or from a URL
proxy = ProxyConfig.from_url("socks5://user:password@1.2.3.4:1080")

client = AsyncClient(deviceId="...", proxy=proxy)
```

`from_url` raises a `ValueError` if the URL is missing the host or the port.

## Several

A `ProxyPool` picks one at random on each connection:

```python
from zarpa.objects.args import ProxyPool

pool = ProxyPool()
pool.add(ProxyConfig.from_url("socks5://1.2.3.4:1080"))
pool.add(ProxyConfig.from_url("http://5.6.7.8:3128"))

client = AsyncClient(deviceId="...", proxy=pool)
```

## For one thing only

With `usage` you decide whether a proxy is for the requests (`ProxyUsage.HTTP`), for the
websocket (`ProxyUsage.WS`) or for everything (`ProxyUsage.ALL`, the default):

```python
from zarpa.objects.args import ProxyUsage

ProxyConfig.from_url("http://5.6.7.8:3128", usage=ProxyUsage.HTTP)
```

## Changing it later

```python
client.proxy = other_proxy      #or client.set_proxy(other_proxy); None removes it
```

---

<div align="center">

[← Errors](errores.md) · [Index](README.md) · [Logging →](registro.md)

</div>
