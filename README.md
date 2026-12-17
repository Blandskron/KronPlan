# KronPlan by Blandskron

**Planning poker en tiempo real para equipos que quieren estimar sin influirse entre sí.** Quien facilita crea una sala y comparte su enlace. Los invitados eligen un nombre y pueden votar sin registrarse. Hasta que se revelan las cartas, cada persona ve su propia elección y quién ha votado, pero no los valores del resto.

[Probar la demostración en GitHub Pages](https://blandskron.github.io/KronPlan/) · [Instalación local](#instalar-kronplan) · [Guía de producto](docs/PRODUCT.md) · [Cambios](CHANGELOG.md)

![KronPlan en modo oscuro con cuatro personas votando una historia](docs/screenshots/current/votacion-dark-1440.png)

## Una ronda de principio a fin

1. **Crea la sala.** Regístrate o inicia sesión. En **Mis salas**, elige **Nueva sala**. Puedes añadir historias o empezar con una estimación libre.
2. **Invita al equipo.** Pulsa **Compartir** y envía el enlace por un canal privado. Cada invitado puede elegir un nombre, una mascota y un color.
3. **Voten en privado.** Elijan una carta y cámbienla si lo necesitan. El servidor mantiene ocultos los valores ajenos hasta la revelación.
4. **Revelen y conversen.** Quien facilita pulsa **Revelar votos**. Pueden comparar las estimaciones, repetir la ronda o guardar el resultado de la historia.

La [página de demostración](https://blandskron.github.io/KronPlan/) utiliza cartas ficticias y capturas. Para participar en una sesión real necesitas el enlace de una sala en una instancia de KronPlan.

## Vídeo del recorrido

Recorrido narrado de 2:25 sobre la versión actual, con subtítulos en español. [Verlo con capítulos en GitHub Pages](https://blandskron.github.io/KronPlan/#video) o [descargar el mp4](docs/media/kronplan-walkthrough.mp4).

[![Fotograma del vídeo: la mesa revela cuatro votos de 5 con consenso](docs/media/kronplan-video-poster.png)](https://blandskron.github.io/KronPlan/#video)

<details>
<summary>Capítulos</summary>

| Tiempo | Capítulo |
| --- | --- |
| `00:00` | 01 · Presentación de KronPlan |
| `00:15` | 02 · Registro y Mis salas |
| `00:25` | 03 · Nueva sala e historias |
| `00:40` | 04 · Invitados sin cuenta |
| `00:50` | 05 · Mesa en vivo y voto privado |
| `01:05` | 06 · Baraja larga y personaje |
| `01:16` | 07 · Recreo y capa de juego |
| `01:36` | 08 · Revelación y consenso |
| `01:54` | 09 · Ronda sin consenso |
| `02:10` | 10 · Temas y cierre |

La narración usa una voz sintética. Los [subtítulos](docs/media/kronplan-walkthrough.es.vtt) contienen el texto completo.

</details>

## Capturas de la aplicación

| [Inicio](docs/screenshots/current/inicio-light-1440.png) | [Mis salas](docs/screenshots/current/salas-dark-1440.png) |
| --- | --- |
| ![Inicio en tema claro](docs/screenshots/current/inicio-light-1440.png) | ![Panel de salas en tema oscuro](docs/screenshots/current/salas-dark-1440.png) |
| **Invitación** | **Resultados** |
| ![Entrada como invitado](docs/screenshots/current/invitacion-dark-1440.png) | ![Cartas reveladas](docs/screenshots/current/resultados-light-1440.png) |

### En el teléfono

| Crear sala | Votar | Revelar |
| --- | --- | --- |
| ![Formulario móvil en claro](docs/screenshots/current/crear-light-390.png) | ![Votación móvil en oscuro](docs/screenshots/current/votacion-dark-390.png) | ![Resultados móviles en claro](docs/screenshots/current/resultados-light-390.png) |

[Acceso](docs/screenshots/current/acceso-dark-1440.png) · [Registro](docs/screenshots/current/registro-light-390.png) · [Ver las ocho pantallas en claro y oscuro, móvil y escritorio](docs/screenshots/current/), además de los [límites de la sala](docs/screenshots/limits/) y las [páginas de error](docs/screenshots/errors/). Las capturas usan datos de ejemplo. La mesa muestra cuatro sesiones conectadas por WebSocket. En acceso y registro puedes mostrar las contraseñas mientras escribes o usar el gestor de contraseñas del navegador.

## Instalar KronPlan

KronPlan requiere **Python 3.12 o posterior**. La versión declarada es **1.1.0** en [pyproject.toml](pyproject.toml). Consulta las [notas de cambios](CHANGELOG.md) y las [versiones publicadas](https://github.com/Blandskron/KronPlan/releases).

### Desarrollo local con SQLite

Clona el repositorio y ejecuta estos comandos en PowerShell desde su raíz.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
$env:DJANGO_DEBUG = "True"
python manage.py migrate
python manage.py runserver
```

En macOS o Linux usa `source .venv/bin/activate` y `export DJANGO_DEBUG=True`. Abre [localhost:8000](http://localhost:8000/). Crea una sala y abre el enlace en una ventana privada para probar el flujo de invitado. Sin `REDIS_URL`, el canal en memoria sirve para un solo proceso.

### Entorno local con PostgreSQL y Redis

Con Docker Compose y una clave temporal en PowerShell puedes probar los tres servicios de [docker-compose.yml](docker-compose.yml).

```powershell
$env:DJANGO_SECRET_KEY = python -c "import secrets; print(secrets.token_urlsafe(64))"
docker compose up --build -d
```

Abre [localhost:8000](http://localhost:8000/) y usa `docker compose down` para detener los servicios. Las credenciales de ejemplo de Compose son solo para desarrollo local.

### Despliegue

Usa un servidor ASGI con soporte WebSocket, PostgreSQL y Redis. Configura `DJANGO_DEBUG=False`, una clave secreta propia, `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS`, `DATABASE_URL` y `REDIS_URL`. Revisa [.env.example](.env.example) y los [controles de seguridad](SECURITY.md). No subas secretos al repositorio.

## Tecnología y pruebas

Django 6.1, Channels y Daphne gestionan las salas. La interfaz usa plantillas de Django, CSS y JavaScript nativo. [KronDesignSystem](docs/KDS.md) proporciona los tokens y las fuentes locales. Puedes elegir Claro, Oscuro o Sistema desde la cabecera.

Con el entorno de desarrollo activado, ejecuta las pruebas en PowerShell.

```powershell
python -m ruff check .
python manage.py check
python manage.py makemigrations --check --dry-run
python -m pytest . --cov --cov-report=term-missing
python -m playwright install chromium
$env:DJANGO_ALLOW_ASYNC_UNSAFE = "true"
try { python -m pytest -m e2e } finally { Remove-Item Env:DJANGO_ALLOW_ASYNC_UNSAFE }
```

[Arquitectura](docs/ARCHITECTURE.md) · [Producto](docs/PRODUCT.md) · [Marca y diseño](docs/KDS.md) · [Decisiones](docs/DECISIONS.md) · [Pruebas](docs/TESTING.md) · [Integración continua](https://github.com/Blandskron/KronPlan/actions/workflows/ci.yml)

## Contribuciones y licencia

Abre las PR de trabajo hacia `develop`. La promoción a `main` se realiza por PR y GitHub Pages sirve el [index.html](index.html) de esa rama. Consulta [CONTRIBUTING.md](CONTRIBUTING.md) y [AGENTS.md](AGENTS.md). Para informar de vulnerabilidades sigue [SECURITY.md](SECURITY.md).

[Licencia MIT](LICENSE) · KronPlan by Blandskron
