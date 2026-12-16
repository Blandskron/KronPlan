---
name: blandskron-git-branching
description: Crea, actualiza o cambia ramas verificando origen, nombre y divergencia.
---

# blandskron-git-branching

## Caso de decisión

Si el nombre ya existe en origin, determina primero si corresponde a tu tarea y quién trabaja en ella.

## Entradas y precondiciones

ID, tipo, alcance, propietario y remoto verificados. Exige árbol limpio o aislamiento seguro antes de cambiar rama.

## Procedimiento

1. Ejecuta `git fetch origin`, `git branch -avv` y `git worktree list`. Confirma la base con `git rev-parse origin/develop`. Si falta, aplica bootstrap. Busca colisiones y PR existentes antes de crear otra rama.
2. Usa `tipo/id-slug` en minúsculas ASCII con número o prefijo y número. Ejemplo `git switch -c feature/kp-42-acceso origin/develop`. Tipos permitidos por flow.py: feature, fix, hotfix, docs, refactor, test, chore, ci, perf, security y spike. Comprueba el upstream antes del push y especifica la rama temporal de destino.
3. Actualiza primero por avance rápido cuando sea posible. En ramas compartidas coordina merge con la base y repite CI. Rebase solo en rama exclusiva y sin reescritura publicada. Objetivo inferior a un día laboral. Al segundo revisa bloqueos y divide. Justifica más de cinco días laborales.

## Límites

Sin force push, reset de permanentes, nombres personales, datos sensibles ni ramas de respaldo permanentes.

## Resultado y cierre

Confirma rama, SHA base y `git status -sb`. Informa divergencia, propietario y siguiente revisión si la rama continúa abierta.

## Referencias locales

- [CONTRIBUTING.md](../../../CONTRIBUTING.md)
- [.github/scripts/flow.py](../../../.github/scripts/flow.py)
