---
name: blandskron-git-hygiene
description: Revisa ramas después de un merge o en la revisión semanal y determina qué limpieza es segura.
---

# blandskron-git-hygiene

## Caso de decisión

Si la punta de la rama avanzó tras el squash, conserva la rama y presenta los commits posteriores al responsable.

## Entradas y precondiciones

Repositorio, propietario, autorización y rama concreta. Consulta `git status -sb`, `git worktree list`, `git fetch --prune origin` y `git branch -avv`. Prune solo actualiza referencias locales obsoletas.

## Procedimiento

1. Inventaría antigüedad, PR, destino, forks, dependencias y trabajo exclusivo local o remoto. Verifica `gh pr view` con estado MERGED, headRefOid, mergeCommit y baseRefName. Comprueba que el SHA integrado pertenece al destino actualizado.
2. Compara SHA de cabeza de la PR con punta local y remota actual mediante `git rev-parse` y `git ls-remote`. Tras squash revisa también diff integrado y commits posteriores. La falta de ascendencia por sí sola no demuestra pérdida ni integración. Ante diferencias conserva la rama.
3. Con autorización y evidencia completa limpia solo la temporal confirmada, idealmente al integrar o al día hábil siguiente. Sal primero de la rama, usa borrado seguro local y verifica remoto antes y después. Si el squash impide borrado seguro, exige revisión y permiso específico para esa rama. A 7 días solicita revisión y a 14 acuerda reactivar, dividir, cerrar o conservar con vencimiento.

## Límites

Nunca borres main, develop, tags, líneas vigentes, ramas ajenas, dependientes o con trabajo pendiente. Sin borrado por edad, borrado masivo forzado ni automatización que alcance permanentes.

## Resultado y cierre

Entrega por rama SHA, PR, evidencia, decisión y pendientes con dueño. Comprueba de nuevo referencias y árbol tras limpiar.

## Referencias locales

- [CONTRIBUTING.md](../../../CONTRIBUTING.md)
- [docs/engineering/PROTECTIONS.md](../../../docs/engineering/PROTECTIONS.md)
