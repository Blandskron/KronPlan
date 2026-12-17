# Política de seguridad

## Versiones con soporte

| Versión | Soporte |
| ------- | ------- |
| 1.0.x   | Sí      |
| < 1.0   | No      |

Sólo la última versión menor recibe arreglos. No hay ramas de mantenimiento.

## Cómo reportar

**No abras un issue público.** Usa
[Report a vulnerability](https://github.com/Blandskron/KronPlan/security/advisories/new),
que es privado hasta que haya un arreglo.

Ayuda mucho incluir:

- Qué rompe, en una frase.
- Cómo reproducirlo. Un `curl` o unos frames de WebSocket valen más que una descripción.
- Qué consigue quien lo explota: leer votos ajenos antes del reveal, actuar como facilitador
  sin serlo, entrar en una sala que no es suya, ejecutar algo en el navegador de otra
  persona.
- La versión o el commit.

Respondemos en un plazo de 5 días hábiles con si lo reproducimos y un plazo estimado. Si el
fallo es real, el aviso se publica junto con el arreglo, con crédito salvo que prefieras
quedar anónimo.

## Lo que consideramos vulnerabilidad

El modelo de amenazas de este proyecto gira alrededor de una idea: **una sala es una reunión,
y lo único que de verdad hay que proteger dentro es el voto antes del reveal.**

Cuenta como vulnerabilidad:

- Leer el voto de otra persona antes de que el facilitador revele, por WebSocket, por HTTP o
  por cualquier otra vía.
- Ejecutar una acción de facilitador (revelar, reiniciar, activar historia, guardar
  estimación, abrir recreo, apagar la capa de juego) sin ser el dueño de la sala.
- Suplantar la identidad de otro participante, o cambiar la apariencia del asiento ajeno.
- Acceder a una sala sin conocer su `public_id`, o enumerarlos.
- XSS a través de nombres de invitado, títulos o descripciones de historias.
- Cualquier cosa que evada `AllowedHostsOriginValidator` en el handshake del WebSocket.

No cuenta:

- Que quien tenga el enlace pueda entrar. Es el diseño: el `public_id` **es** la credencial
  (ver ADR-004 en `docs/DECISIONS.md`).
- Que el facilitador vea cosas que los invitados no. También es el diseño.
- Resultados de escáneres sin un impacto demostrable.
- Ausencia de rate limiting en la capa de juego más allá de los límites que ya aplica
  `rooms/services.py`, salvo que muestres cómo degrada la sala.
- Despliegues mal configurados por terceros (`DEBUG=True` en producción, `SECRET_KEY`
  filtrada, Redis abierto a internet). El proyecto obliga a configurarlo bien —
  `DJANGO_SECRET_KEY` y `DJANGO_ALLOWED_HOSTS` son obligatorias con `DJANGO_DEBUG=False` —
  pero no puede impedir que alguien las ponga mal.

## Controles de la aplicación

### 1. Autorización

Django valida quién puede administrar la sala. Las acciones de facilitación requieren
comprobar la propiedad de la sala en el servidor, incluso si la interfaz oculta el botón.

### 2. Privacidad de los votos

Mientras `voting_status` sea `voting`, los eventos de participación comunican quién votó
sin incluir el valor. El estado inicial permite recuperar el voto propio mediante
`your_vote`. Los valores ajenos se muestran una vez revelada la ronda.

### 3. Identidad de invitados

La sesión de Django asocia un token de invitado a cada sala. El servidor identifica
al participante a partir de esa sesión. No publiques cookies, identificadores de sala
ni datos reales de participantes en informes de errores o capturas.

### 4. Seguridad de WebSockets
- **Riesgo:** Inyección de mensajes, spam de reconexiones o escucha de salas ajenas.
- **Mitigación:**
  - Validación cruzada entre la conexión WebSocket y la sesión HTTP (`AuthMiddlewareStack`).
  - Validación del origen de la conexión (`AllowedHostsOriginValidator`).
  - Verificación estricta de pertenencia (un participante solo se suscribe al grupo Channel de su propia sala).
  - Límites de frecuencia en el consumidor.

La aplicación ASGI aplica `AllowedHostsOriginValidator`. Los clientes con un origen no incluido en
`DJANGO_ALLOWED_HOSTS` son rechazados antes de establecer la conexión.

### 5. Prevención de Enumeración
- **Riesgo:** Un atacante intenta barrer identificadores enteros secuenciales (`/p/1`, `/p/2`) para encontrar salas privadas.
- **Mitigación:** El enlace usa un identificador generado por [generate_public_id](rooms/utils.py). Trata el enlace como una invitación privada.

### 6. Entrada de usuarios

Django escapa los valores de las plantillas. En las actualizaciones de la sala se
construyen nodos y se asigna el texto con `textContent`. Tratar los nombres, las
descripciones de historias y los mensajes recibidos como datos.

### 7. Content Security Policy

[El middleware](config/middleware.py) genera un nonce por petición. La directiva
`script-src` admite el origen de la aplicación y el nonce de la respuesta. La sala
posiciona asientos mediante atributos de estilo. Las fuentes se sirven localmente.
`DJANGO_CSP_REPORT_ONLY=true` permite evaluar cambios en modo de informe.

### 8. Límites de recursos

El consumidor limita la frecuencia de escritura por conexión mediante
`WRITE_MAX_IN_WINDOW` y `WRITE_WINDOW_SECONDS`. La capacidad de cada sala se limita con
`MAX_PARTICIPANTS`. Ante un voto rechazado, la interfaz recupera la selección confirmada.

### 9. Vigencia de la sesión en sockets abiertos

- **Riesgo:** `AuthMiddlewareStack` resuelve `scope["user"]` una sola vez, al conectar. Si la
  autorización se queda ahí, cerrar sesión no le quita a nadie el control de la sala hasta que
  cierre la pestaña: sigue pudiendo revelar, reiniciar, cambiar la baraja y expulsar.
- **Mitigación:** `PokerConsumer.live_actor()` relee la sesión del almacén en cada acción de
  facilitador y delega en `django.contrib.auth.get_user`, que además comprueba el hash de sesión,
  así que un cambio de contraseña también corta el socket abierto.

### 10. Acceso y registro

[El formulario de acceso](accounts/forms.py) aplica el [contador de intentos](accounts/throttling.py)
por nombre de usuario. Un acceso válido limpia el contador. Un tercero podría agotar
temporalmente los intentos de otra persona. El registro utiliza los validadores de Django
y no comparte este contador.

Los dos formularios usan POST y CSRF. La casilla para mostrar contraseñas solo cambia la
visibilidad local. Al volver a la página, los campos deben permanecer enmascarados. Los
errores de autenticación no incluyen la contraseña ni confirman si existe el usuario.

### 11. Suplantación del facilitador

- **Riesgo:** Un invitado puede ponerse el nombre del facilitador y, como el facilitador puede
  expulsar, confundirlos no es cosmético.
- **Mitigación:** `is_facilitator` viaja en el estado del participante —no es secreto, sus
  controles se ven— y la mesa dibuja la marca en el asiento.

### 12. Configuración de producción

- Define `DJANGO_SECRET_KEY` y `DJANGO_ALLOWED_HOSTS` al usar `DJANGO_DEBUG=False`.
- Define `DATABASE_URL` con `postgres://` o `postgresql://` en producción. Sin esta variable, la configuración recurre a SQLite.
- `DJANGO_CSRF_TRUSTED_ORIGINS` debe contener los orígenes HTTPS públicos separados por comas.
- Revisa HSTS, cookies seguras, redirección HTTPS y correo antes de desplegar. Entrega los secretos al contenedor en tiempo de ejecución.
