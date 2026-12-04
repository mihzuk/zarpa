<a href="README.md"><img src="../imagenes/zarpa.svg" width="48" align="right" alt="zarpa"></a>

<sub>📖 [Documentation](README.md) › Logging</sub>

# Logging

zarpa tells what it does inside: the requests, the websocket, the reconnections. By default it
only shows what matters.

```python
import zarpa
from zarpa.utils import loglevel

zarpa.set_log_level(loglevel.DEBUG)     #everything: every request and every event
zarpa.set_log_level(loglevel.INFO)      #the usual
zarpa.set_log_level(loglevel.DISABLE)   #nothing
```

To save it to a file as well:

```python
zarpa.enable_file_logging("zarpa.log")
zarpa.disable_file_logging()
```

In `DEBUG` the log includes every request (route, body, headers and proxy), but zarpa crosses
out the secrets before writing them: the session's SID (`NDCAUTH: sid=***`), the password when
logging in, verification codes and the proxy's user and password. Even so, the log has the IDs
of your account and your chats: check it before sharing it.

---

<div align="center">

[← Proxies](proxys.md) · [Index](README.md) · [Stability and versions →](estabilidad.md)

</div>
