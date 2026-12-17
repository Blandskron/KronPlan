# Arquitectura de KronPlan

## 1. Visión General
El sistema sigue una arquitectura monolítica modular basada en Django, donde el servidor es la fuente de verdad (Server-Side Authority). Se utiliza Django Channels y Redis para mantener sincronizados a los participantes de la sala en tiempo real.

## 2. Aplicaciones (Módulos)
El proyecto se divide en dos aplicaciones Django:

- **`accounts`**: Gestión de usuarios autenticados, registro, login y sesiones.
- **`rooms`**: Todo lo demás. Salas, enlaces públicos (`public_id`), identidades de invitados,
  issues, la máquina de estados de la votación y la capa de tiempo real.

La identidad autenticada pertenece a Django. El registro válido inicia sesión y abre
**Mis salas**. El acceso usa `LoginView` y `SpanishAuthenticationForm`, que aplica los límites de
intentos. Django valida el destino `next`. La plantilla [compartida](../templates/registration/_access.html)
mantiene el envío POST con CSRF y funciona sin JavaScript. La salida también utiliza POST.

La [guía de instalación](../README.md#instalar-kronplan) cubre SQLite y Docker Compose.
El frontend usa plantillas, CSS y JavaScript nativo. Consulta [diseño](KDS.md),
[pruebas](TESTING.md), [seguridad](SECURITY.md) y [decisiones](DECISIONS.md).

## 3. Límites de Responsabilidad
- **Backend (Django)**: Valida todas las acciones, autoriza a los usuarios y mantiene el estado. Calcula resultados estadísticos y determina qué información es visible.
- **Frontend (HTML/JS/CSS)**: Renderiza el estado proporcionado por el backend y envía intenciones de acción (ej. "quiero votar un 5"). El navegador no tiene autoridad sobre la validez del estado.
- **Channel Layer (Redis)**: Actúa como broker de mensajes para distribuir eventos de estado a los clientes conectados vía WebSocket.

## 4. Sala, historia y votación

Los [modelos](../rooms/models.py) distinguen tres estados independientes.

| Campo | Valores | Función |
| --- | --- | --- |
| `PokerRoom.status` | `active`, `closed` | Disponibilidad de la sala |
| `PokerRoom.voting_status` | `voting`, `revealed` | Aceptación y visibilidad de los votos |
| `Issue.status` | `pending`, `active`, `estimated` | Progreso de la historia |

Una sala nueva permite votar sin historia activa. Cada `Participant` tiene un voto actual.
Revelar cierra la votación y permite conocer los valores. Reiniciar limpia los votos y abre
otra ronda. El facilitador puede activar historias y guardar la estimación final.
[Los servicios](../rooms/services.py) validan los permisos, las transiciones y la baraja.

## 5. Conexión y eventos WebSocket

Daphne sirve ASGI. `AllowedHostsOriginValidator` comprueba el origen y `AuthMiddlewareStack`
carga la sesión. [El consumidor](../rooms/consumers.py) identifica al participante en
`/ws/room/<public_id>/` y usa el grupo `room_<public_id>`. En desarrollo local sin Redis,
la capa de canales en memoria requiere un único proceso. Para compartir eventos entre
procesos se usa Redis.

Las acciones llevan `type` y sus parámetros en el nivel superior, por ejemplo
`{"type":"vote.cast","value":"5"}`. El valor `null` retira un voto. El consumidor devuelve
los errores de validación al emisor. La sesión de Django conserva la identidad del invitado
por sala en `guest_tokens`.

- `room.state` envía el estado inicial en `payload`. Durante la votación, los valores de los demás permanecen ocultos. `your_vote` restaura la selección propia al reconectar.
- `participant.joined` y `participant.left` reflejan la primera conexión y la última desconexión del participante. `is_facilitator` identifica su rol.
- `participant.voted` solo comunica `participant_id` y `has_voted` junto al tipo.
- `room.reveal` genera `room.revealed` con participantes y resultados. `room.reset` genera `room.resetted`.
- `issue.activate` e `issue.finish` producen `issue.activated` e `issue.finished` y reinician la ronda.
- `player.hit`: Alguien lanzó un objeto a otra persona. Payload exacto:
  `{"thrower_id": 1, "target_id": 2, "item": "tomate"}`. Es cosmético y deliberadamente
  estrecho: no transporta información de voto (ver ADR-005).
- `room.playful_changed`: El facilitador activó o desactivó la capa de juego para la sala.
- `player.moved`: Posición de alguien durante el recreo, en coordenadas normalizadas
  `{"participant_id": 1, "x": 0.25, "y": 0.75}`. **Efímero**: se reenvía y no se persiste.
  El servidor descarta en silencio lo que llegue más rápido que un movimiento cada 110 ms,
  lo rechaza si el recreo está cerrado, y nunca lo encola.
- `participant.updated`: Alguien cambió su mascota o su color. Lleva el estado completo del
  participante, con la misma regla de privacidad que el resto.
- `room.recess_changed`: Se abrió o cerró el recreo. Al revelar se emite antes del
  `room.revealed`, y sólo si había un recreo abierto.
- `participant.removed`: El facilitador expulsó a alguien. Payload exacto:
  `{"participant_id": 7}`. Deliberadamente estrecho, igual que `player.hit`: no lleva
  el voto, ni el motivo, ni quién lo decidió. Al expulsado le llega este evento y
  acto seguido se le cierra el socket con el código `4403`; el resto de la mesa ve
  desaparecer el asiento sin recargar.
- `room.closed`: El facilitador cerró la sala. Sin payload. Lo emite la vista HTTP de
  cierre, que hasta entonces sólo escribía una fila: los sockets abiertos seguían vivos
  y nadie dentro se enteraba. El cliente recarga para que la vista decida qué ve cada uno.
  Con la sala cerrada, el consumidor responde `4403` a cualquier socket nuevo salvo el
  del facilitador. El cliente recarga una vez ante un `4403` sin aviso previo.
- `room.deck_changed`: El facilitador alternó entre las dos barajas. Lleva
  `{"deck": [...], "expanded": true|false, "cleared_participant_ids": [3, 9]}`. La
  última lista es quién se quedó sin voto porque su carta ya no existe: sin ella esas
  personas se enterarían al revelar, y no antes.
