# Design System — KronPlan

## 1. Arquitectura en dos capas

La [distribución local de KDS](KDS.md) resuelve los valores de marca y tema.
[style.css](../static/css/style.css) adapta esos valores a las vistas de Django.
La preferencia se conserva en `kronplan-theme`, con lectura de `planning-pocket-theme`
para instalaciones anteriores. `data-theme-mode` indica la preferencia y
`data-theme` siempre contiene `dark` o `light`.

## 2. Color y contraste

Consultar la [matriz oficial](KDS.md#matriz-oficial) antes de modificar un componente.
La acción primaria usa el par neutro de botón. Los enlaces usan el acento de texto,
el foco usa el anillo de KDS y las selecciones usan el fondo específico de marca.
Reservar `--kron-brand-base` para decoración. Verificar texto y controles sobre
cada fondo real, incluidas superficies translúcidas y estados de error.

Las caras de cartas sin seleccionar usan blanco y negro de KDS. El paño y el
panel de acceso mantienen la pareja fija de fondo oscuro y texto claro
(`--felt`, `--felt-deep`, `--felt-text`). Cambiar ambos lados juntos.

## 3. Tipografía

| Rol | Familia | Pesos | Uso |
| --- | --- | --- | --- |
| `--font-display` | `Inter` | `600`, `700`, `800` | Encabezados `h1`–`h3`, marca, valores grandes de resultados (`letter-spacing: -0.03em`). |
| `--font-sans` | `Inter` | `400`, `500`, `600`, `700` | Navegación, formularios, descripciones, badges y controles. |
| `--font-mono` | `JetBrains Mono` | `500`, `600`, `700` | Cartas de Fibonacci, códigos de sala (`#public_id`), cifras estadísticas (`tabular-nums`). |

---

## 4. Espaciado, Radios, Elevación y Movimiento

- Usar la escala oficial de `--kron-space-1` a `--kron-space-8` (4, 8, 12, 16, 24 y 32 px).
- **Radios oficiales:**
  - `--radius-sm: 8px` (badges internos, botones compactos, cartas pequeñas)
  - `--radius-md: 12px` (inputs, cartas de baraja, ítems de lista)
  - `--radius-lg: 16px` (tarjetas de sala, paneles de resultado, mesa)
  - `--radius-xl: 24px` (contenedores principales, auth card, bottom-sheet móvil)
  - `--radius-pill: 999px` (botones de acción, switches, status pills)
- La barra superior usa `--chrome` sobre el fondo del tema. Las tarjetas comparten
  `--kron-shadow` y los controles usan el foco de KDS.
- Movimiento breve con `--kron-motion` y `--kron-ease`. Respetar `prefers-reduced-motion`.

---

## 5. Iconografía y Sprites Vectoriales

- **Iconografía UI (estilo Lucide SVG):** centralizada en [`templates/partials/_icons.html`](../templates/partials/_icons.html) (`viewBox="0 0 24 24"`, trazo `1.8`, esquinas redondeadas `round`, heredando `currentColor`).
- **Sprites de mesa:** [`templates/rooms/_table_sprite.html`](../templates/rooms/_table_sprite.html) unifica mascotas, caras, objetos lanzables y puntos de recreo usando tinta obsidiana `#0D1020` y acentos de KronPlan.
- **Clases reutilizables del sistema:** `.kp-icon`, `.kp-badge`, `.kp-glass`, `.kp-bento` declaradas en [`static/css/style.css`](../static/css/style.css).
