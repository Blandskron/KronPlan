# KronPlan — Producto y UX

## 1. Visión del Producto
KronPlan permite estimar historias en equipo. El facilitador comparte un enlace, cada persona vota en privado y el grupo compara las cartas al revelarlas.

## 2. Personas

### Persona 1: Facilitador
- **Perfil**: Scrum Master, Product Owner o Tech Lead.
- **Necesidades**: Crear salas rápidamente sin fricción. Compartir el link al instante por chat o videollamada. Controlar el flujo de la sesión (cuándo se revela, cuándo se reinicia). Mantener el enfoque del equipo en la estimación.
- **Permisos**: Crear sala, invitar, iniciar votación, revelar, reiniciar, cerrar sala, gestionar tareas (issues), alternar entre la baraja corta y la completa, y **expulsar a un participante** de la sala (ver ADR-007).

### Persona 2: Participante Invitado
- **Perfil**: Desarrollador, QA o Diseñador de un equipo ágil.
- **Necesidades**: Entrar a la sala con un solo click y su nombre, sin crear cuenta. Entender inmediatamente cómo votar. Ver quién más está en la sala. Conocer los resultados una vez revelados.
- **Permisos**: Entrar, votar, cambiar voto (antes del reveal), salir. NO puede revelar, gestionar la sala, cambiar la baraja ni expulsar a nadie. Puede ser expulsado por el facilitador.

## 3. Flujos Principales

### Crear una sala

1. En la portada, pulsa **Crear cuenta gratis** o **Ingresar**. Con sesión iniciada, la portada abre **Mis salas**.
2. Para registrarte, elige un nombre de usuario, escribe la contraseña dos veces y pulsa **Crear cuenta**. La sesión se inicia automáticamente. El acceso admite gestores de contraseñas y pegado.
3. En **Mis salas**, pulsa **Nueva sala**, escribe el nombre y elige **Crear sala y entrar**.
4. Pulsa **Compartir** y envía el enlace al equipo por un canal privado. Si el navegador bloquea el portapapeles, copia el enlace seleccionado en el diálogo.

### Entrar por invitación

Abre el enlace, escribe un nombre y pulsa **Tomar asiento**. Elegir mascota y color es opcional. No necesitas registrarte. Si corriges el nombre, se conservan tus elecciones. Al volver a abrir el enlace en la misma sesión del navegador, recuperas tu asiento mientras la sala siga abierta y tengas acceso.

### Votar

1. La persona que facilita puede activar una historia o empezar una estimación libre.
2. Cada participante elige una carta y puede cambiarla antes de la revelación. Solo se ve quién votó.
3. Solo quien facilita puede pulsar **Revelar votos**. El resumen muestra el total, la cantidad y el porcentaje por carta. El promedio y el rango usan solo votos numéricos. Hay consenso cuando se recibió al menos un voto y todas las cartas emitidas coinciden, incluidas las especiales.
4. Quien facilita puede seleccionar una carta como **Estimación final** y pulsar **Guardar** para cerrar la historia. **Nueva ronda** limpia los votos, el resumen y la selección final sin cerrar la historia activa.

## 4. Arquitectura de Información e Interfaz (Sala)

### Layout Principal
- La cabecera muestra la sala, la acción **Compartir** y el estado de la conexión en texto.
- La lista de historias señala cuál está en estimación y muestra el resultado al finalizarla.
- La mesa muestra la historia activa o **Estimación libre** y el recuento de votos. Antes de revelar, cada participante solo ve si los demás ya votaron.
- Los asientos se distribuyen en anillo. Si el espacio disponible impide separarlos, pasan a filas. En móvil se recorren horizontalmente. La corona identifica a quien facilita la sesión y **Tú** señala tu asiento. Pulsa un nombre para consultar el nombre completo y el rol. Un participante ausente conserva su asiento y su voto. Al reconectar, la lista se actualiza con los participantes que siguen en la sala.
- **Bottom (Baraja)**: Cartas grandes y accesibles. Por defecto ocho —`0, 1, 2, 3, 5, 8, 13, ?`—; el facilitador las amplía a `0, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, ?, ☕` con el interruptor «Baraja larga». En móvil la mano se recorre de lado. Las flechas mueven el foco entre cartas, Inicio y Fin saltan a los extremos y Enter o Espacio eligen la carta. Pulsar otra cambia el voto y repetir la elegida lo retira. Si el facilitador acorta la baraja, se conservan los votos válidos. Quien eligió una carta retirada recibe un aviso para volver a votar.
- **Controles de Facilitador**: **Revelar votos** y **Nueva ronda**.

## 5. Sistema de diseño

Los [tokens y roles de producto](KDS.md) definen la interfaz Django.
La raíz `.kron` con `data-brand="kronplan"` recibe los tokens locales `--kron-*`.
La hoja de la aplicación los traduce a roles de producto como `--bg`, `--surface` y `--accent`.

- **Temas:** oscuro por defecto, claro y sistema. La preferencia se aplica antes del CSS. Validar contraste WCAG 2.2 AA por pantalla.
- **Tipografía:** Inter local para títulos y cuerpo, JetBrains Mono local para cartas, códigos y cifras, con respaldo del sistema.
- **Escala, forma y movimiento:** base espacial de 4 px, radios de `8/12/16/24/999 px`, iconografía Lucide SVG (`templates/partials/_icons.html`), microinteracciones de 150–250 ms y respeto estricto de `prefers-reduced-motion`.

### Contraste de superficies fijas

**Una superficie que no cambia con el tema no puede llevar texto de un token que sí cambia.**

Hay tres de esas superficies: la **cara de la carta** (`--card-face`, clara siempre, porque una carta es un objeto claro), el **panel de marca** del login y el registro (oscuro siempre) y el **paño** (`--felt`). El texto encima debe derivarse de la propia superficie (`--card-ink` o tokens fijos calibrados para esa superficie) y nunca usar tokens variables entre temas como `--muted` o `--text-soft`.

### Carcasa móvil

Por debajo de 821px la interfaz deja de comportarse como una página y pasa a comportarse como una
aplicación. Ver la [guía visual](ROOM_VISUAL_DESIGN.md) para el detalle de la sala; en resumen:

- Barra superior fija y compacta con la identidad y el tema, respetando `env(safe-area-inset-top)`.
- La cabecera y las pestañas comparten destinos. Hasta 820 px se usa la barra inferior.
  Los visitantes tienen Inicio, Ingresar y Crear cuenta. Con sesión se muestran Mis salas,
  Nueva sala y Salir. La salida requiere POST y CSRF. La página actual lleva subrayado y
  `aria-current="page"`. El enlace de salto lleva directamente al contenido.
- El icono de tema recorre los tres modos. El selector nativo permite elegir directamente
  Claro, Oscuro o Sistema. Ambos conservan la misma preferencia al navegar.
- El pie enlaza al código fuente sin enviar la URL de origen. Se oculta en la mesa
  hasta 700 px para dejar espacio a la baraja.
- En la sala, la baraja se ancla encima de la barra de pestañas inferior, reservando la suma de ambas alturas para votar con un solo toque sin perder la navegación.
- `100dvh` en lugar de `100vh`, y `env(safe-area-inset-*)` en todo lo anclado.

### Recreo durante la votación

Quien facilita abre o cierra el recreo para toda la sala. Cada persona puede
mover su avatar tocando el suelo, usando las flechas con el suelo enfocado
o activando una de las cuatro estaciones. La cafetera muestra una taza y los
avatares cercanos saludan. La pausa es visual y permite votar o cambiar de carta.
Los desplazamientos son inmediatos con movimiento reducido o efectos desactivados.
Al revelar, el recreo desaparece y los votos se muestran en la mesa.

### Límites de la sala

Antes de cerrar, quien facilita ve cuántas personas siguen conectadas y qué
ocurrirá. Al cerrar, quien está dentro recibe el aviso y quien estaba
desconectado encuentra la sala cerrada al reconectar. Una sala llena indica su
tope y permite volver a intentarlo. La expulsión explica que la sala sigue
abierta y no ofrece reintentar. Cada puerta lleva a Mis salas o al inicio según
haya sesión. [Capturas](screenshots/limits/).
