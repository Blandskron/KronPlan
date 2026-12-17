---
name: blandskron-git-quality-gates
description: Verifica G1 a G5 antes de integrar cambios o publicar una versión.
---

# blandskron-git-quality-gates

## Caso de decisión

Si una prueba local pasa y el mismo control falla en CI, investiga el SHA integrable y el entorno antes de declarar conformidad.

## Entradas y precondiciones

Diff, SHA integrable, perfil B, configuración real de CI y evidencia local y remota. Identifica qué cambió desde la última ejecución.

## Procedimiento

1. G1 verifica tarea, rama, autor, trailers, firma aplicable y PR. G2 ejecuta `python -m ruff check .`, `python -m pytest .`, `python manage.py check` y `python manage.py makemigrations --check --dry-run`. Repite la matriz de ci.yml, cobertura general mínima 80 % y objetivo de dominio y servicios 90 % o más. Comprueba formato y tipos cuando estén configurados.
2. Ejecuta los pasos de ci.yml para check --deploy, collectstatic y construcción y arranque Docker. Usa `DJANGO_ALLOW_ASYNC_UNSAFE=true` solo para `python -m pytest -m e2e`. En UI compara capturas en ambos temas y tamaños, teclado, contraste y movimiento reducido. En sala verifica privacidad multisesión y permisos.
3. G3 revisa secretos, dependencias, análisis estático aplicable, permisos, datos y migraciones. Exige aceptación formal de riesgos altos o críticos. G4 confirma revisión independiente, conversaciones resueltas y checks del SHA actual. G5 verifica documentación, artefacto reproducible, separación de entornos, despliegue y recuperación.

## Límites

No desactives checks ni reduzcas umbrales. Ante fallo de main frena promociones, corrige o revierte por PR urgente y confirma recuperación.

## Resultado y cierre

Entrega resultados por gate, comandos, SHA, omisiones justificadas y enlaces. Fallos o evidencia obligatoria ausente bloquean el cierre.

## Referencias locales

- [AGENTS.md](../../../AGENTS.md)
- [.github/workflows/ci.yml](../../../.github/workflows/ci.yml)
- [docs/TESTING.md](../../../docs/TESTING.md)
- [docs/SECURITY.md](../../../docs/SECURITY.md)
