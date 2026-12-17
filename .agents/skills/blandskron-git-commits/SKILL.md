---
name: blandskron-git-commits
description: Revisa el índice y prepara un commit convencional o el mensaje final de squash.
---

# blandskron-git-commits

## Caso de decisión

Si el índice mezcla dos tareas, identifica las rutas ajenas y conserva intacto su contenido y estado de preparación.

## Entradas y precondiciones

Tarea, diff, autor principal y controles ejecutados. Confirma la rama temporal y el alcance autorizado.

## Procedimiento

1. Compara `git status --short`, `git diff` y `git diff --cached`. Selecciona rutas explícitas con `git add -- ruta`. Si hay trabajo ajeno en el índice, detente antes del commit. Comprueba `git diff --cached --check` y revisa contenido, secretos, binarios, datos personales y cambios incompatibles.
2. Redacta en español `tipo(ámbito): descripción`. Usa feat, fix, docs, refactor, test, chore, build, ci, perf, style, revert o security. Explica el motivo y marca incompatibilidad con `!` o pie `BREAKING CHANGE:`. Firma si la política lo exige.
3. En cada commit asistido añade tras una línea vacía el `Co-authored-by` del asistente que participó, por ejemplo `Co-authored-by: Codex <codex@openai.com>` o `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. Nunca atribuyas a un asistente que no intervino. Preserva autor y demás trailers. Verifica `git show -s --format=fuller HEAD` y `git log -1 --format='%(trailers:key=Co-authored-by)'` antes de publicar. Comprueba también el texto final de squash y el SHA resultante.

## Límites

No uses `--no-verify`, cambies credenciales, reescribas commits existentes ni publiques sin autorización. Si falta el trailer del asistente que participó detén la publicación y comunica la discrepancia.

## Resultado y cierre

Entrega SHA, rutas, resultado de controles y verificación de coautoría. Una propuesta de squash aún requiere comprobar el mensaje integrado.

## Referencias locales

- [CONTRIBUTING.md](../../../CONTRIBUTING.md)
- [AGENTS.md](../../../AGENTS.md)
