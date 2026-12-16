---
name: blandskron-git-workflow
description: Coordina una unidad de trabajo de KronPlan antes de editar y hasta su entrega por PR.
---

# blandskron-git-workflow

## Caso de decisión

Si la base cambia mientras preparas el commit, revisa qué dependencias y pruebas se ven afectadas antes de continuar.

## Entradas y precondiciones

Petición, ID pendiente, dependencias y criterios comprobables. Lee en orden AGENTS.md, PLAN.md, docs/ARCHITECTURE.md y docs/PRODUCT.md.

## Procedimiento

1. Comprueba `git status -sb`, `git fetch origin`, ramas y PR. Aísla cambios ajenos en un worktree autorizado o detén la edición. Aplica branching desde origin/develop actualizado y anota el SHA base.
2. Implementa una tarea. Escribe primero pruebas de reglas críticas. Conserva autoridad Django, privacidad antes del reveal y protocolo. Revisa `git diff` y archivos nuevos. Ejecuta quality-gates y actualiza documentación. Retira una fila del plan solo si el alcance está validado.
3. Aplica commits y pull-request. Revisa la base otra vez antes de publicar. Si cambia, integra de forma segura y repite controles. Tras confirmar merge aplica hygiene. Usa Git, PR y CHANGELOG para trazabilidad.

## Límites

Sin stash automático, cambios directos en permanentes, publicación no autorizada ni avance a otra fase.

## Resultado y cierre

Reporta SHA, pruebas, capturas pertinentes, PR y bloqueos. Distingue implementación, integración y promoción. Detente tras esta unidad.

## Referencias locales

- [AGENTS.md](../../../AGENTS.md)
- [PLAN.md](../../../PLAN.md)
- [docs/ARCHITECTURE.md](../../../docs/ARCHITECTURE.md)
- [docs/PRODUCT.md](../../../docs/PRODUCT.md)
