# Trabajo pendiente

Cada fila KP indica una rama y una PR homónima a develop salvo la promoción. Dependencias por número. Aplicar [ADR-010](docs/DECISIONS.md) y [contrato visual](docs/KDS.md). Eliminar la fila solo al validar su alcance.

Exigir en cada PR controles de AGENTS.md, revisión humana y diff. En documentación comprobar enlaces y render. En gobierno simular aceptación y rechazo sin cambios destructivos. En toda UI adjuntar antes/después en ambos temas a 390 y 1440 px, comprobar sistema y persistencia sin destello, teclado, foco, WCAG 2.2 AA, zoom, textos largos, overflow, movimiento reducido, errores, modales y deshabilitados aplicables. Retirar CSS sustituido y revisar diferencias sin regenerar referencias a ciegas. En sala ejecutar e2e y verificar permisos y privacidad en dos sesiones. Revertir cada unidad por PR recuperando lo indicado.

## Fase 5 · QA y promoción

| KP | Rama | Dep. | Objetivo y alcance | Aceptación | Riesgo y reversión |
|---|---|---|---|---|---|
| 55 | test/kp-55-integral | — | rooms/tests, Playwright y docs/TESTING | ASGI multisesión desde creación hasta reconexión, reveal y reset, sin votos ajenos en DOM ni frames previos, contraste y Lighthouse público ≥95 rendimiento y 100 accesibilidad, prácticas y SEO | Regresión, revertir unidad causante |
| 56 | chore/kp-56-candidato | 55 | CHANGELOG, pyproject y guías | CI verde, hashes, humo y recuperación probada, aprobación humana | Inconsistencia, retirar candidato |
| 57 | develop | 56 | PR develop → main | Revisar SHA, merge commit autorizado, CI de main, sincronización sin publicar release y que develop sigue existiendo tras la promoción | Fallo, parar promoción y revertir vía PR |
