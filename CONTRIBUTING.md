# Cómo contribuir a zarpa

Gracias por echar una zarpa. Esto es lo que hace falta para que un cambio entre rápido.

## Montarla en local

```bash
git clone https://github.com/mihzuk/zarpa
cd zarpa
python -m venv .venv
.venv/bin/pip install -e ".[dev]"      # en Windows: .venv\Scripts\pip
```

## Antes de abrir un pull request

```bash
python herramientas/sincrono.py
python -m unittest discover -s tests -t .
ruff check .
mypy
```

- **Solo la API asíncrona se escribe a mano.** La síncrona (`zarpa/api/_sync`) se genera desde
  `zarpa/api/_async` con `python herramientas/sincrono.py`: cambia el asíncrono, genera y sube los
  dos. Una prueba falla si lo generado no está al día.

- **Pruebas sin red.** Las pruebas no se conectan a AltAmino: usan los dobles de `tests/ayudantes.py`, que apuntan cada petición (método, ruta y datos) y devuelven lo que se les diga. Cada función nueva de la API lleva una prueba que compruebe su ruta y sus datos.
- **Probado en vivo.** Si añades o cambias una petición, pruébala contra AltAmino y dilo en el pull request («probado en vivo»). Nunca pegues correos, contraseñas, SID ni Device IDs.
- **Lo que no rompe.** No cambies el nombre ni los parámetros de una función pública sin avisar: hay bots que dependen de ella.

## Commits

Usamos [commits convencionales](https://www.conventionalcommits.org/es/): de ellos salen solas las versiones y el CHANGELOG.

- `feat: blogs de un usuario` → función nueva (sube la versión menor).
- `fix: el websocket se reconecta tras un corte` → arreglo (sube la de parche).
- `docs:`, `test:`, `ci:`, `chore:`, `refactor:` → no publican versión.
- Un cambio que rompe algo lleva `!` (`feat!:`) y una línea `BREAKING CHANGE:` que explique qué hay que cambiar.

## Versiones

release-please mantiene abierto un pull request «chore: versión X.Y.Z» con el CHANGELOG. Al fusionarlo se crea la etiqueta, la Release de GitHub y se publica en PyPI.
