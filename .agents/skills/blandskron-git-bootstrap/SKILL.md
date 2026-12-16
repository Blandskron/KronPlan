---
name: blandskron-git-bootstrap
description: Inventaría el repositorio al crear, clonar o migrar su flujo Git y ordena la adopción por ciclos.
---

# blandskron-git-bootstrap

## Caso de decisión

Si develop ya existe y contiene commits exclusivos, entrega una propuesta de conciliación que conserve esos commits y sus PR.

## Entradas y precondiciones

Destino, remoto esperado, acceso disponible y política. Verifica identidad y conserva el árbol antes de preparar cambios.

## Procedimiento

1. Usa `git status -sb`, `git remote -v` sin divulgar credenciales, `git ls-remote --heads --tags origin`, `gh pr list --state open --limit 1000`, `gh workflow list` y `gh api repos/{owner}/{repo}/deployments --paginate`. Completa paginación si hay más resultados. Revisa permisos, dependencias, clientes y skills existentes.
2. Ciclo 0 registra inventario y perfil B. Comprueba main y CI. Si falta develop, confirma autorización y SHA verde de origin/main antes de crearla. Si existe, analiza `git log --left-right --oneline origin/main...origin/develop` y PR pendientes.
3. Ciclo 1 prepara protección y plantillas. Ciclo 2 prueba gates, release, fallo, rollback y limpieza squash en entorno aislado. Ciclo 3 reconcilia PR y consumidores, comprueba un clon limpio y descubrimiento sin PDF. Ciclo 4 programa como tareas higiene semanal, auditoría mensual y revisión de métricas.

## Límites

No borres ni renombres durante el inventario, reinicialices develop ni instales copias duplicadas. Los cambios remotos requieren autorización.

## Resultado y cierre

Entrega inventario, decisiones, bloqueos y pendientes en PLAN sin historial. Distingue instalación, descubrimiento en sesión nueva y escenarios verificados.

## Referencias locales

- [PLAN.md](../../../PLAN.md)
- [docs/engineering/PROTECTIONS.md](../../../docs/engineering/PROTECTIONS.md)
- [CONTRIBUTING.md](../../../CONTRIBUTING.md)
