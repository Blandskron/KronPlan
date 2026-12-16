# Contrato visual de KronPlan · KP-01

## Diagnóstico al 15 de diciembre de 2026

[KronPlan 1.0.1](https://github.com/Blandskron/KronPlan/tree/6b184033e397ec1255e3a439d7aa0a238396089a) partía de main limpia, única rama remota, sin tags ni PR abiertas. [CI](https://github.com/Blandskron/KronPlan/actions/runs/45691215314) y [Pages](https://github.com/Blandskron/KronPlan/actions/runs/45691214919) verdes en ese SHA. Pages acredita el showcase. El SHA del servidor Django en producción queda sin verificar.

Las guías locales describen el estado previo. style.css traduce primitivas violetas a roles de producto. base.html depende de Google Fonts y resuelve el tema antes de pintar. index.html mantiene su propia inicialización. Conservar la navegación móvil, los SVG compatibles y la geometría de la mesa. Evitar que la cascada sin capas oculte reglas de la capa kron.

Referencia reproducible de vistas principales con el servidor de pruebas Django y Chromium, usuarios ficticios y tres invitados en mesa. Landing, login, registro, dashboard, creación, ingreso y mesa a 1440×900 y 390×844 en claro y oscuro. Red HTTPS externa bloqueada, fuentes de respaldo. WSGI permite revisar composición. La sincronización real requiere una prueba ASGI aparte.

## Fuente y distribución

[KDS 980c122](https://github.com/Blandskron/KronDesignSystem/tree/980c1229320e7b8849ce16c708780378ea0d41a2a8c8d6943dd19b6e5f70b168), [catálogo](https://blandskron.github.io/KronDesignSystem/) y [npm](https://www.npmjs.com/package/@blandskron/design-system/v/0.1.0-alpha.1). El registro de marcas contiene KronPlan #D97706. Repositorio y latest declaran 0.1.0-alpha.1. El tarball exporta `.` a `./dist/tokens.js` y `./*` a `./dist/*`. Coinciden por SHA-256 los dos CSS y dos WOFF2 seleccionados con el dist local de ese checkout. Sin garantía de igualdad del resto ni de compilación limpia.

Decisión para KP-20 según [integración](https://github.com/Blandskron/KronDesignSystem/blob/980c122/docs/INTEGRATION.md) y [temas](https://github.com/Blandskron/KronDesignSystem/blob/980c122/docs/THEMING.md). Fijar la dependencia exacta de desarrollo con package-lock.json. Ejecutar npm ci --ignore-scripts y concatenar dist/core.css y dist/brands/kronplan.css en ese orden en static/kds/kronplan.css. Copiar assets/inter.woff2 y assets/jetbrains-mono.woff2 bajo static/kds/assets con licencias y avisos. Versionar la selección, verificar hashes regenerando en CI y servir una hoja con Django static y collectstatic. Sin Node, CDN ni JS de KDS en producción. Actualizar por PR con diff de tokens, licencias, capturas y prueba aislada dentro y fuera de la raíz. Revertir lock, selección y enlace juntos.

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

## Aplicación propuesta

- En html usar `class="kron" data-brand="kronplan"`. Antes del CSS leer kronplan-theme con respaldo planning-pocket-theme, validar light, dark o system, mantener dark por defecto ante ausencia o fallo. Resolver system con matchMedia, escuchar cambios solo en ese modo y guardar la preferencia original. Aplicar data-theme light o dark, color-scheme y metadatos coherentes incluso en Pages.
- Inter 450/650, cuerpo 1rem, ayuda .875rem, título 2rem e interlínea 1.5. JetBrains Mono para cifras y códigos. Espacios 4/8/12/16/24/32 px, radio 8 px, borde 1 px, sin sombra. Controles de 44 px e iconos de 20 px. Reusar Lucide local compatible con nombre accesible en el botón. Transición 160 ms ease-out y alternativa sin movimiento.
- Una acción primaria neutra por contexto, secundaria con borde, terciaria como enlace. Etiqueta persistente, ayuda y error asociado al campo. Carga con aria-busy y bloqueo de doble envío, vacío con siguiente acción, éxito anunciado y error con recuperación. Usar disabled nativo y mantener legible el motivo.
- Mesa neutra con asientos en anillo, nombre, rol y estado textual. Conservar pares fijos cara/tinta, paño/texto y panel de acceso/texto hasta sustituir cada pareja completa. Carta elegida con fondo selected, marca visible y aria-pressed. Antes del reveal solo indicar participación ajena. Tras revelar mostrar valores, distribución etiquetada y consenso según Django. Respetar zonas seguras y desplazamiento horizontal de la baraja.
- Inventario actual en static/brand con logotipos y monocromos claro/oscuro, isotipo, favicon y tarjeta social. Probar monocromo oscuro sobre claro e inverso sobre oscuro. Mantener originales hasta aprobación visual. Variantes ámbar, metadatos y arte social renovado son propuestas pendientes de aprobación.
