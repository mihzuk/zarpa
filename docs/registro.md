<a href="README.md"><img src="imagenes/zarpa.svg" width="48" align="right" alt="zarpa"></a>

<sub>📖 [Documentación](README.md) › Registro</sub>

# Registro (logging)

zarpa cuenta lo que hace por dentro: las peticiones, el websocket, las reconexiones. Por
defecto solo enseña lo importante.

```python
import zarpa
from zarpa.utils import loglevel

zarpa.set_log_level(loglevel.DEBUG)     #todo: cada petición y cada evento
zarpa.set_log_level(loglevel.INFO)      #lo normal
zarpa.set_log_level(loglevel.DISABLE)   #nada
```

Para guardarlo también en un archivo:

```python
zarpa.enable_file_logging("zarpa.log")
zarpa.disable_file_logging()
```

En `DEBUG` el registro incluye cada petición (ruta, cuerpo, cabeceras y proxy), pero zarpa tacha
los secretos antes de escribirlos: el SID de la sesión (`NDCAUTH: sid=***`), la contraseña al
iniciar sesión, los códigos de verificación y el usuario y la contraseña del proxy. Aun así, el
registro lleva los IDs de tu cuenta y de tus chats: revísalo antes de compartirlo.

---

<div align="center">

[← Proxys](proxys.md) · [Índice](README.md) · [Estabilidad y versiones →](estabilidad.md)

</div>
