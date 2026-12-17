---
name: blandskron-git-pull-request
description: Prepara, revisa o integra una PR y comprueba su ruta y método de merge.
---

# blandskron-git-pull-request

## Caso de decisión

Si una PR a main procede de una rama llamada develop en un fork, rechaza esa ruta aunque las pruebas pasen.

## Entradas y precondiciones

ID, rama, SHA de origen y destino, diff completo y autorización para la acción solicitada.

## Procedimiento

1. Comprueba PR existentes y `git diff origin/develop...HEAD` para trabajo temporal. Abre o actualiza un borrador hacia develop. Incluye objetivo, exclusiones, pruebas, impacto en seguridad, datos, dependencias y compatibilidad, migraciones, rollback, capturas y checklist.
2. Temporal → develop por squash convencional con coautorías. Solo develop interna → main por merge commit para preservar ascendencia. Sincroniza cambios exclusivos por PR interna main → develop con merge commit. Verifica método y origen real, incluso si un fork usa el mismo nombre.
3. Consulta `gh pr view` y `gh pr checks`. Verifica conversaciones resueltas, controles sobre la versión integrable, aprobación humana independiente vigente y responsables aplicables. Tras conflictos o cambios materiales resuelve en temporal, repite CI y solicita revisión nueva. Mantén borrador si falta evidencia.

## Límites

No cuentes IA como revisión independiente, aceptes conflictos en bloque, fusiones directamente a main desde CLI ni deduzcas permiso de merge o release de una PR.

## Resultado y cierre

Entrega URL, base, cabeza, método y pendientes. Tras merge autorizado verifica estado MERGED, SHA, trailers y ascendencia del lote promovido antes de la limpieza.

## Referencias locales

- [CONTRIBUTING.md](../../../CONTRIBUTING.md)
- [.github/pull_request_template.md](../../../.github/pull_request_template.md)
- [.github/scripts/flow.py](../../../.github/scripts/flow.py)
