# Trabajo pendiente

Cada fila KP indica una rama y una PR homónima a develop salvo la promoción. Dependencias por número. Aplicar [ADR-010](docs/DECISIONS.md) y [contrato visual](docs/KDS.md). Eliminar la fila solo al validar su alcance.

Exigir en cada PR controles de AGENTS.md, revisión humana y diff. En documentación comprobar enlaces y render. En gobierno simular aceptación y rechazo sin cambios destructivos. En toda UI adjuntar antes/después en ambos temas a 390 y 1440 px, comprobar sistema y persistencia sin destello, teclado, foco, WCAG 2.2 AA, zoom, textos largos, overflow, movimiento reducido, errores, modales y deshabilitados aplicables. Retirar CSS sustituido y revisar diferencias sin regenerar referencias a ciegas. En sala ejecutar e2e y verificar permisos y privacidad en dos sesiones. Revertir cada unidad por PR recuperando lo indicado.


## Fase 0 · Investigación y línea base

| KP | Rama | Dep. | Objetivo y alcance | Aceptación | Riesgo y reversión |
|---|---|---|---|---|---|
| 01 | docs/kp-01-contrato | — | Validar diagnóstico, matriz y plan en docs/KDS.md, DECISIONS y PLAN | Comparar npm y checkout, revisar 28 capturas, ADR y enlaces en PR | Deriva documental, corregir contrato |

## Fase 1 · Flujo y gobierno

| KP | Rama | Dep. | Objetivo y alcance | Aceptación | Riesgo y reversión |
|---|---|---|---|---|---|
| 10 | ci/kp-10-bases | 01 | Alinear AGENTS, CONTRIBUTING, plantilla PR y workflows | Probar ambos destinos, bloquear rutas inválidas y tags ajenos a main aun con versión válida | Release indebida, congelar tags y recuperar YAML |
| 11 | chore/kp-11-protecciones | 10 | Preparar reglas en docs/engineering y solicitar autorización aparte | Verificar por API PR, CI, revisión B, CODEOWNERS sensible, conversaciones, tags, sin force ni borrado permanente, merge compatible | Bloqueo, restaurar reglas aprobadas |
| 12 | docs/kp-12-skills | 10 | Crear .agents/skills/blandskron-git-* y referencias locales | Doce SKILL.md autónomos con YAML, entradas, pasos, límites y salida para governance, bootstrap, workflow, branching, commits, pull-request, quality-gates, release, hotfix, rollback, hygiene y audit | Duplicación, retirar conjunto |
| 13 | chore/kp-13-rutas | 12 | Enrutar por evento en AGENTS y adaptadores aplicables, manifest en docs/engineering | Validar nombres, enlaces, perfiles, versiones, hashes, paridad y descubrimiento en sesión nueva sin PDF | Rutas rotas, restaurar manifest y entradas |
| 14 | ci/kp-14-gates | 10 | Automatizar G1–G5 en .github y scripts | Probar identidad, nombres, formato, secretos, dependencias, revisión y artefacto inmutable con casos negativos | Falsos positivos, recuperar validadores |
| 15 | test/kp-15-adopcion | 11,13,14 | Simular A01–A05 en repos temporales y documentar auditoría | 12 escenarios mínimos, perfiles A/B/C, fallo CI, squash seguro, hotfix, rollback, propagación, reinstalación, clon limpio e higiene semanal y métricas mensuales con responsable | Borrado indebido, aislar simulador |

## Fase 2 · Distribución y temas

| KP | Rama | Dep. | Objetivo y alcance | Aceptación | Riesgo y reversión |
|---|---|---|---|---|---|
| 20 | chore/kp-20-kds | 10,14 | Fijar paquete, lock, scripts y static/kds | Dos builds idénticos, licencias, fixture aislada y collectstatic sin red en navegador | Deriva, recuperar lock y estáticos |
| 21 | feature/kp-21-temas | 20 | Integrar raíz y puente de roles en base.html y style.css | Tres preferencias, clave antigua, almacenamiento denegado y cambio de SO en vivo | Destello, recuperar inicializador |

## Fase 3 · Componentes y marca

| KP | Rama | Dep. | Objetivo y alcance | Aceptación | Riesgo y reversión |
|---|---|---|---|---|---|
| 30 | feature/kp-30-controles | 21 | Botones, campos, avisos y diálogos en partials y CSS | Probar jerarquía, carga, vacío, error, éxito y foco de retorno | Colisión, retirar componente |
| 31 | feature/kp-31-marca | 21 | Revisar static/brand, favicon, meta y tarjeta social en base | Validar contraste de logos, isotipo y previsualización con aprobación humana | Identidad errónea, restaurar SVG |

## Fase 4 · Pantallas

| KP | Rama | Dep. | Objetivo y alcance | Aceptación | Riesgo y reversión |
|---|---|---|---|---|---|
| 40 | feature/kp-40-navegacion | 30,31 | Cabecera, pie, pestañas y selector en base | Acceso y salida con teclado y áreas seguras | Solape, recuperar carcasa |
| 41 | feature/kp-41-landing | 40 | landing.html | CTA conduce al flujo correcto por sesión | Enlace roto, recuperar portada |
| 42 | feature/kp-42-acceso | 40 | registration/login y register | Crear cuenta, validar errores y entrar | Bloqueo, restaurar formularios |
| 43 | feature/kp-43-panel | 42 | accounts/dashboard | Lista vacía, activa e histórica navegable | Pérdida de acceso, restaurar lista |
| 44 | feature/kp-44-crear | 43 | rooms/create_room | Crear sala y copiar enlace válido | Duplicado, recuperar formulario |
| 45 | feature/kp-45-ingreso | 44 | rooms/join_guest | Nombre inválido y reingreso conservan identidad válida | Sesión perdida, restaurar ingreso |
| 46 | feature/kp-46-mesa | 45 | rooms/room_detail y CSS de paño | Historia, conexión y anillo sin solapes | Geometría, recuperar escenario |
| 47 | feature/kp-47-asientos | 46 | room_detail y _table_sprite | Rol, nombres largos y presencia al reconectar | Confusión, recuperar asientos |
| 48 | feature/kp-48-baraja | 47 | room_detail y CSS de cartas | 8 y 13 cartas, cambiar voto y retirar carta inválida sin filtrar valores | Privacidad, restaurar mano |
| 49 | feature/kp-49-resultados | 48 | room_detail y resumen | Solo facilitador revela, consenso, promedio y reinicio limpian estado | Resultado obsoleto, recuperar resumen |
| 50 | feature/kp-50-recreo | 47 | Sprite, avatares y recreo en room_detail | Activar, mover y cerrar al revelar con movimiento reducido | Interferencia, restaurar animaciones |
| 51 | feature/kp-51-limites | 45 | close_room_confirm, room_closed, room_full y room_removed | Confirmar cierre, capacidad y veto con socket 4403 | Reingreso indebido, recuperar vistas |
| 52 | feature/kp-52-errores | 40 | 404.html y 500.html | Simular errores sin DEBUG, conservar códigos y navegación | Fallo recursivo, restaurar HTML |
| 53 | docs/kp-53-showcase | 41,49,50,51,52 | index.html, README, guías y screenshots | Pages con rutas relativas, ambos temas y capturas vigentes | Desfase, recuperar showcase |
| 54 | docs/kp-54-video | 53 | Revisar docs/media y README | Si quedó obsoleto renovar vídeo y capítulos o desvincular hasta renovación | Evidencia antigua, retirar enlace |

## Fase 5 · QA y promoción

| KP | Rama | Dep. | Objetivo y alcance | Aceptación | Riesgo y reversión |
|---|---|---|---|---|---|
| 55 | test/kp-55-integral | 15,54 | rooms/tests, Playwright y docs/TESTING | ASGI multisesión desde creación hasta reconexión, reveal y reset, sin votos ajenos en DOM ni frames previos, contraste y Lighthouse público ≥95 rendimiento y 100 accesibilidad, prácticas y SEO | Regresión, revertir unidad causante |
| 56 | chore/kp-56-candidato | 55 | CHANGELOG, pyproject y guías | CI verde, hashes, humo y recuperación probada, aprobación humana | Inconsistencia, retirar candidato |
| 57 | develop | 56 | PR develop → main | Revisar SHA, merge commit autorizado, CI de main y sincronización sin publicar release | Fallo, parar promoción y revertir vía PR |
