# Estrategia de Testing

Siguiendo el principio de la Pirámide de Tests, priorizamos pruebas rápidas y de bajo nivel para las reglas críticas del negocio, y usamos pruebas End-to-End para flujos integrales.

## 1. Unit Tests (Mayor volumen, más rápidos)
Enfocados en el dominio, servicios puros y reglas de negocio.
**Objetivos:**
- Máquina de estados: Transiciones válidas e inválidas de la votación en `PokerRoom`.
- Cálculo de estadísticas: Promedio, consenso, exclusión de valores no numéricos (`?`, `☕`).
- Permisos (Puros): Funciones que deciden si un Rol X puede ejecutar Acción Y.

*Herramienta:* `pytest`.

## 2. Integration Tests
Valida la interacción entre módulos, la base de datos y WebSockets.
**Objetivos:**
- ORM: Creación de salas con `public_id` único, identidad y voto actual de cada participante.
- Services y Views: Respuestas HTTP a acciones, creación de identidades de invitados, mantenimiento de sesiones.
- Django Channels: Conexión WebSocket, pertenencia a grupos (rooms), recepción y transmisión de payloads de estado correctos según la fase de la ronda.

*Herramienta:* `pytest-django`, `channels.testing`.

## 3. End-to-End (E2E) Tests (Solo flujos críticos)

Playwright cubre [acceso y registro](../accounts/test_access.py), [navegación](../test_navigation.py),
[portada y Pages](../test_landing.py), [mesa](../rooms/test_e2e.py), [controles](../rooms/test_controls.py),
[marca](../test_brand.py) y [temas](../test_kds.py). La suite de navegador se ejecuta aparte.
Consulta los [comandos de PowerShell](../README.md) o usa una terminal POSIX.

```bash
DJANGO_ALLOW_ASYNC_UNSAFE=true python -m pytest -m e2e
```

Requieren el navegador una sola vez: `python -m playwright install chromium`.

**Por qué una corrida aparte.** Los tests de navegador necesitan dos cosas que el resto de la suite
no quiere:

- La política `WindowsProactorEventLoop`. Importar `daphne` instala la política `Selector`, que en
  Windows no tiene transporte de subprocesos, así que Playwright no puede arrancar Chromium.
  `conftest.py` la cambia sólo cuando está definida `DJANGO_ALLOW_ASYNC_UNSAFE`.
- `DJANGO_ALLOW_ASYNC_UNSAFE`. El loop de Playwright hace que Django vea un contexto async y rechace
  cada consulta síncrona. No se define globalmente **a propósito**: ese chequeo es justo el que
  detectaría una llamada cruda al ORM colándose en un método async del consumer, y eso vale la pena
  conservarlo en la corrida normal.

### Ronda con WebSockets reales

[La prueba ASGI](../rooms/test_round_asgi.py) arranca Daphne en un proceso local con
SQLite temporal, migraciones e InMemoryChannelLayer. Dos contextos de Chromium separados
registran al facilitador, crean una sala y acceden por invitación. Comprueba los mensajes
recibidos y las cartas ocultas antes y después de reconectar, la recuperación del voto
propio, la revelación y la nueva ronda. No requiere credenciales ni servicios externos.
No sustituye una prueba distribuida con Redis y PostgreSQL.

[Los controles de ronda](../rooms/test_controls.py) verifican un contraste mínimo
de 4,5 a 1 en los textos de Revelar y Nueva ronda en ambos temas.

Para medir la portada pública sin sesión, usar la imagen con estáticos recopilados y
`DJANGO_DEBUG=False`. Ejecutar en una instancia local aislada que sirva la portada en
el puerto indicado, con Chrome instalado y sin extensiones.

```bash
npx --yes lighthouse@13.9.0 http://127.0.0.1:18755/ --chrome-flags="--headless=new --disable-extensions" --only-categories=performance,accessibility,best-practices,seo --output=json --output-path=stdout
```

Exigir rendimiento móvil ≥95 y 100 en accesibilidad, buenas prácticas y SEO.
Un informe sin traza válida no permite evaluar rendimiento. Conservar las cifras en la PR.

### Pruebas de interfaz con WSGI

Las demás pruebas con `live_server` usan WSGI, sin WebSocket.

- Se ejercita de verdad todo lo que ocurre al cargar: asientos sobre el anillo (sin solapes ni
  desbordes, de 2 a 14 personas), el abanico, la identidad, el contador del paño, la accesibilidad,
  el estado de una sola persona y que el móvil no se desplace de lado.
- La coreografía que normalmente dispara un broadcast (reveal, lanzamiento, recreo) se ejecuta
  llamando a las funciones del cliente, porque lo que hay que proteger es la coreografía.
- El despacho — que un mensaje `room.revealed` o `player.hit` llegue a esas funciones — está cubierto
  por los tests de consumer en `test_websockets.py`.

*Herramienta:* `Playwright` (Python).

## 4. Cobertura

El umbral de CI es **80 % general**, que es el objetivo declarado en `AGENTS.md`, con cobertura de ramas activada.

```bash
pytest . --cov --cov-report=term-missing
```

La configuración vive en `pyproject.toml`, con cobertura de ramas activada. Quedan fuera las
migraciones, los propios archivos de test, `asgi.py`, `wsgi.py` y `settings_test.py`: medir
cobertura sobre código generado o sobre los tests mismos infla el número sin decir nada.

El objetivo para dominio y servicios es al menos 90 %. Usa el informe de la ejecución
actual para consultar las líneas sin cobertura.

Para validar la capa de canales contra un Redis real (superando el bloqueo `brpop_timeout=5` s),
`rooms/test_channel_layer.py` incluye `test_live_redis_channel_layer_survives_past_blocking_pop_timeout`
activada mediante `REDIS_LIVE_URL`:

```bash
REDIS_LIVE_URL=redis://127.0.0.1:6379/0 pytest rooms/test_channel_layer.py -v
```

## 5. Qué corre en CI

`.github/workflows/ci.yml` valida las PR hacia `develop` y `main`:

- `ruff check` sobre todo el repositorio.
- La suite por defecto en Python 3.12 y 3.13, con el umbral de cobertura.
- Los tests de navegador, con `DJANGO_ALLOW_ASYNC_UNSAFE=true` y Chromium.
- `manage.py check`, `makemigrations --check`, y —esto es lo que no cubre la suite—
  `check --deploy` y `collectstatic` con `DJANGO_DEBUG=False` y el storage real. La suite
  corre con `config.settings_test`, que desactiva whitenoise, HSTS y las cookies seguras; sin
  ese paso, un fallo en la configuración de producción no lo ve nadie hasta el despliegue.
- La imagen Docker se construye **y tiene que arrancar**.

La configuración de pruebas usa un hash rápido solo para datos efímeros. La configuración
de producción se comprueba por separado. Consulta los [controles de integración](../CONTRIBUTING.md).

## 6. Test-First en Reglas Críticas
Escribir primero las pruebas para estas reglas críticas.
- `cast_vote()`
- `reveal_round()`
- `reset_round()`
- Mantenimiento y validación de la identidad del Invitado (`guest identity`).
- Mecanismos de Autorización en el backend.
- Filtrado de valores de votos salientes (Privacidad).
