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

**Cuidado:** en `DEBUG` el registro incluye las cabeceras de las peticiones, con el SID de la
sesión. No compartas ese registro ni lo subas a ningún sitio.
