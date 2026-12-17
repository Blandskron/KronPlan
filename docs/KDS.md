# Identidad y sistema de diseño de KronPlan

KronPlan by Blandskron usa el ámbar oficial de KronDesignSystem, Inter y JetBrains Mono
locales. La aplicación y GitHub Pages comparten la [hoja de producto](../static/css/style.css).
Usar la [matriz de colores](#matriz-oficial) y las [reglas de marca](#kronplan-by-blandskron)
al preparar componentes o material público.

## Fuente y distribución

[KDS 980c122](https://github.com/Blandskron/KronDesignSystem/tree/980c1229320e7b8849ce16c708780378ea0d41a2a8c8d6943dd19b6e5f70b168), [catálogo](https://blandskron.github.io/KronDesignSystem/) y [npm](https://www.npmjs.com/package/@blandskron/design-system/v/0.1.0-alpha.1). El registro de marcas contiene KronPlan #D97706. La versión fijada es 0.1.0-alpha.1. El tarball exporta `.` a `./dist/tokens.js` y `./*` a `./dist/*`. Coinciden por SHA-256 los dos CSS y dos WOFF2 seleccionados con el dist local de ese checkout. Sin garantía de igualdad del resto ni de compilación limpia.

## Distribución reproducible en Django

El [paquete de desarrollo](../package.json) fija `@blandskron/design-system` en
`0.1.0-alpha.1`. El [lock](../package-lock.json) identifica el tarball de npm y su
integridad SHA-512. El [sincronizador](../scripts/kds.mjs) resuelve los exports públicos
`core.css` y `brands/kronplan.css`, los une con un salto LF en ese orden y conserva las
rutas relativas a las dos fuentes. Copia la licencia MIT, los avisos del paquete y los
textos SIL OFL de Inter y JetBrains Mono. Los siete archivos de [static/kds](../static/kds)
se versionan juntos. No editar los generados a mano.

Django y Docker usan los archivos del repositorio directamente. Solo hace falta Node 24
para regenerar o verificar el paquete. La referencia de integración es la [guía de KDS](https://github.com/Blandskron/KronDesignSystem/blob/980c122/docs/INTEGRATION.md).
Para una instalación limpia, desde la raíz:

```bash
npm ci --ignore-scripts
npm run kds:check
npm audit --audit-level=high
```

CI compara SHA-256 con los bytes generados en memoria y falla si falta, sobra o cambia
un archivo. Para actualizar, revisar la versión en npm, los exports, las licencias y
los [temas](https://github.com/Blandskron/KronDesignSystem/blob/980c122/docs/THEMING.md).
Instalar con `npm install --save-dev --save-exact --ignore-scripts @blandskron/design-system@VERSION`
sustituyendo VERSION por el número aprobado. Ejecutar `npm run kds:sync` y repetir la
comprobación limpia. Comparar las siete huellas de dos instalaciones independientes,
revisar el diff del lock y de la matriz, y adjuntar la evidencia a la PR. Para revertir,
restaurar paquete, lock, sincronizador, estáticos y consumidores afectados por PR.

### Prueba aislada

[La prueba de integración](../test_kds.py) ejecuta collectstatic con el almacenamiento
de producción en un directorio temporal y carga `{% static 'kds/kronplan.css' %}` con
los nombres generados por WhiteNoise. Chromium solo recibe la página, la hoja y las
dos fuentes locales. Se comprueban ambas paletas, los controles dentro y fuera de
`.kron` y la carga sin conexión ni JavaScript. En PowerShell, con el entorno Python activo:

```powershell
python -m pytest test_kds.py
$env:DJANGO_ALLOW_ASYNC_UNSAFE = "true"
try { python -m pytest -m e2e test_kds.py } finally { Remove-Item Env:DJANGO_ALLOW_ASYNC_UNSAFE }
```

La plantilla base carga Inter local mediante preload y enlaza la hoja KDS antes
de style.css. La política CSP restringe las fuentes al origen de Django. El script
con nonce resuelve la preferencia antes de las hojas, sincroniza el color del navegador
con --kron-bg y solo sigue el sistema cuando se elige system. Sin almacenamiento
se conserva la elección durante la página actual. Pages usa las mismas fuentes y tokens con rutas relativas.
La página 500 es autónoma: no depende de la plantilla base, copia los valores de la [matriz](#matriz-oficial) y sigue el tema del sistema porque sin nonce no puede ejecutar el script de preferencia.

## Matriz oficial

Core procede de dist/core.css (themes.json y roles de componente). Marca procede de dist/brands/kronplan.css. El generador mezcla hacia negro o blanco para alcanzar contraste y acentúa hover y active. Verificar cada pareja sobre la superficie real.

| Función y uso | Variable | Claro | Oscuro | Fuente |
|---|---|---|---|---|
| Fondo de página | `--kron-bg` | #ffffff | #0d0d0d | Core |
| Lienzo | `--kron-canvas` | #fafafa | #141414 | Core |
| Panel | `--kron-surface` | #f5f5f5 | #1c1c1c | Core |
| Diálogo | `--kron-raised` | #ffffff | #262626 | Core |
| Separación decorativa | `--kron-divider` | #e5e5e5 | #303030 | Core |
| Texto principal | `--kron-text` | #171717 | #f5f5f5 | Core |
| Ayuda | `--kron-secondary` | #525252 | #a3a3a3 | Core |
| Metadatos con contraste validado | `--kron-tertiary` | #737373 | #8a8a8a | Core |
| Límite interactivo | `--kron-control` | #696969 | #a3a3a3 | Core |
| Borde de campo | `--kron-field-border` | #696969 | #a3a3a3 | Core |
| Primario | `--kron-button-bg` | #000000 | #ffffff | Core |
| Etiqueta primaria | `--kron-button-text` | #ffffff | #000000 | Core |
| Muestra de marca | `--kron-brand-base` | #D97706 | #D97706 | Marca |
| Enlace destacado | `--kron-brand-foreground` | #a35905 | #D97706 | Marca |
| Puntero | `--kron-brand-hover` | #864904 | #e08f33 | Marca |
| Pulsación | `--kron-brand-active` | #6a3a03 | #e6a75d | Marca |
| Anillo de foco | `--kron-brand-focus` | #a35905 | #D97706 | Marca |
| Fondo seleccionado | `--kron-brand-selected` | #faecdc | #2a1c0c | Marca |
| Fondo de apoyo | `--kron-brand-subtle` | #fcf4eb | #1d150c | Marca |
| Decoración inactiva | `--kron-brand-disabled` | #f0c99b | #5f370a | Marca |
| Éxito | `--kron-success` | #166534 | #86efac | Core |
| Error | `--kron-error` | #b91c1c | #fca5a5 | Core |
| Advertencia | `--kron-warning` | #92400e | #fcd34d | Core |
| Información | `--kron-info` | #1e40af | #93c5fd | Core |
| Serie de resultados A | `--kron-series-a` | #115e59 | #5eead4 | Core |
| Serie de resultados B | `--kron-series-b` | #6b21a8 | #c4b5fd | Core |

## Aplicación de los tokens

- En html usar `class="kron" data-brand="kronplan"`. Antes del CSS leer kronplan-theme con respaldo planning-pocket-theme, validar light, dark o system, mantener dark por defecto ante ausencia o fallo. Resolver system con matchMedia, escuchar cambios solo en ese modo y guardar la preferencia original. Aplicar data-theme light o dark, color-scheme y metadatos coherentes incluso en Pages.
- Inter 450/650, cuerpo 1rem, ayuda .875rem, título 2rem e interlínea 1.5. JetBrains Mono para cifras y códigos. Espacios 4/8/12/16/24/32 px, radio 8 px, borde 1 px, sin sombra. Controles de 44 px e iconos de 20 px. Reusar Lucide local compatible con nombre accesible en el botón. Transición 160 ms ease-out y alternativa sin movimiento.
- Una acción primaria neutra por contexto, secundaria con borde, terciaria como enlace. Etiqueta persistente, ayuda y error asociado al campo. Carga con aria-busy y bloqueo de doble envío, vacío con siguiente acción, éxito anunciado y error con recuperación. Usar disabled nativo y mantener legible el motivo.
- Mesa neutra con asientos en anillo, nombre, rol y estado textual. Conservar pares fijos cara/tinta, paño/texto y panel de acceso/texto hasta sustituir cada pareja completa. Carta elegida con fondo selected, marca visible y aria-pressed. Antes del reveal solo indicar participación ajena. Tras revelar mostrar valores, distribución etiquetada y consenso según Django. Respetar zonas seguras y desplazamiento horizontal de la baraja.

## KronPlan by Blandskron

La identidad de Django vive en `static/brand/kp31/`. Usar `logo-light.png` sobre fondo claro y
`logo-dark.png` sobre oscuro. Ambos conservan la firma horizontal de Blandskron y el isotipo
de dos cartas de `mark.svg`. El favicon simplifica la carta para tamaños pequeños. La K en
`#0d0d0d` sobre el ámbar `#D97706` tiene contraste de 6,1 a 1. Conservar las proporciones
y el fondo transparente. Los SVG de la carpeta superior se conservan para reversión.

El mensaje público es «Voten en privado. Revelen juntos.». Usar lenguaje directo y
respetuoso. Los avisos explican qué ocurrió y cómo continuar. La interfaz distingue la
persona que facilita del resto del equipo. Las mascotas son opcionales y nunca revelan votos.

Dejar alrededor del isotipo al menos un cuarto de su ancho. Usarlo desde 24 × 24 px.
Para 16 × 16 px usar el favicon simplificado. Evitar distorsiones, recoloraciones y efectos
sobre la firma. No recortar ni reconstruir el logotipo de Blandskron.

Para regenerar los PNG desde `scripts/brand.html` con las fuentes locales, los dos originales
de Blandskron y Chromium de las pruebas, ejecutar `python scripts/render_brand.py`. Revisar
los cambios visuales antes de sustituir archivos. Open Graph y Twitter usan la misma imagen
pública de 1200 × 630 y una URL absoluta basada en el host validado por Django y la ruta
estática local. No incluir nombres, identificadores de sala, enlaces de invitación ni votos.

## Controles compartidos de Django

Usar los parciales de `templates/partials/` con `only` para aislar el contexto.

- `_button.html` recibe `label`, `variant` (primary, secondary o danger), `type`, `block_width` y `disabled`. Reservar el envío automático para formularios de navegación con un botón sin nombre. Durante la petición se bloquea y muestra «Enviando…». Al volver desde la caché del navegador se recupera el texto.
- `_fields.html` recibe `form`. Para campos de texto individuales usar `_field.html` con `field`. Conservar los identificadores de Django para etiquetas, ayuda y errores. La ayuda admite HTML de confianza definido por el proyecto.
- `_notice.html` muestra errores con `error` y `message`, o una acción de inicio con `empty`, `title`, `message`, `url` y `action`. Sin argumentos monta la única región de avisos de la mesa para `showToast`.
- `_dialog.html` recibe `id`, `title`, `description` y `action`. Abrir con `showModal()`, dar foco a Cancelar y devolverlo al disparador al cerrar. Escape nunca confirma. Insertar nombres dinámicos con `textContent`. El servidor sigue validando permisos.

## Variables de producto

La acción primaria usa el par neutro de botón. Los enlaces usan el acento de texto,
el foco usa el anillo de KDS y las selecciones usan el fondo específico de marca.
Reservar `--kron-brand-base` para decoración. Verificar texto y controles sobre
cada fondo real, incluidas superficies translúcidas y estados de error.

Las caras de cartas sin seleccionar usan blanco y negro de KDS. El paño y el
panel de acceso mantienen la pareja fija de fondo oscuro y texto claro
(`--felt`, `--felt-deep`, `--felt-text`). Cambiar ambos lados juntos.

### Tipografía

| Rol | Familia | Pesos | Uso |
| --- | --- | --- | --- |
| `--font-display` | `Inter` | `600`, `700`, `800` | Encabezados `h1`–`h3`, marca, valores grandes de resultados (`letter-spacing: -0.03em`). |
| `--font-sans` | `Inter` | `400`, `500`, `600`, `700` | Navegación, formularios, descripciones, badges y controles. |
| `--font-mono` | `JetBrains Mono` | `500`, `600`, `700` | Cartas de Fibonacci, códigos de sala (`#public_id`), cifras estadísticas (`tabular-nums`). |

---

### Espaciado, Radios, Elevación y Movimiento

- Usar la escala oficial de `--kron-space-1` a `--kron-space-8` (4, 8, 12, 16, 24 y 32 px).
- **Radios de producto**
  - `--radius-sm: 8px` (badges internos, botones compactos, cartas pequeñas)
  - `--radius-md: 12px` (inputs, cartas de baraja, ítems de lista)
  - `--radius-lg: 16px` (tarjetas de sala, paneles de resultado, mesa)
  - `--radius-xl: 24px` (contenedores principales, auth card, bottom-sheet móvil)
  - `--radius-pill: 999px` (botones de acción, switches, status pills)
- La barra superior usa `--chrome` sobre el fondo del tema. Las tarjetas comparten
  `--kron-shadow` y los controles usan el foco de KDS.
- Movimiento breve con `--kron-motion` y `--kron-ease`. Respetar `prefers-reduced-motion`.

---

### Iconografía y Sprites Vectoriales

- **Iconografía UI (estilo Lucide SVG):** centralizada en [`templates/partials/_icons.html`](../templates/partials/_icons.html) (`viewBox="0 0 24 24"`, trazo `1.8`, esquinas redondeadas `round`, heredando `currentColor`).
- **Sprites de mesa:** [`templates/rooms/_table_sprite.html`](../templates/rooms/_table_sprite.html) unifica mascotas, caras, objetos lanzables y puntos de recreo usando tinta obsidiana `#0D1020` y acentos de KronPlan.
- **Clases reutilizables del sistema:** `.kp-icon`, `.kp-badge`, `.kp-glass`, `.kp-bento` declaradas en [`static/css/style.css`](../static/css/style.css).
