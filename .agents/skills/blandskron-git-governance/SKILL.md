---
name: blandskron-git-governance
description: Determina el perfil, la autoridad y las excepciones al iniciar una tarea o cambiar políticas Git.
---

# blandskron-git-governance

## Caso de decisión

Si el único revisor tiene acceso de lectura, registra la revisión como consultiva y bloquea la integración hasta verificar una aprobación elegible.

## Entradas y precondiciones

Objetivo, repositorio, riesgo, instrucciones vigentes y permisos verificables. Consulta el ADR-010 y las reglas efectivas antes de decidir.

## Procedimiento

1. Contrasta `gh repo view --json nameWithOwner,defaultBranchRef` y las reglas de ambas ramas con el contrato local. Distingue propuestas de controles activos.
2. Aplica BLK-ENG-001 v1.0 y anexo A.1 con la excepción de KronPlan. Main entrega, develop integra. Blandskron revisa la excepción el 15-03-2027. Perfil B exige una aprobación humana independiente vigente, conversaciones resueltas, revisión de responsables sensibles y CI verde. Comprueba quién puede aprobar y el SHA revisado.
3. A permite revisión propia con CI en proyectos individuales y exige revisión externa o riesgo aceptado para publicar cambios críticos. C exige dos revisores independientes en alto riesgo, incluido el responsable. R añade líneas soportadas con dueño, fin y backports. Mantén B aquí. Ante conflicto de autoridad pausa la acción afectada y solicita resolución.

## Límites

No rebajes el perfil, simules revisión humana ni alteres permisos, secretos o protecciones. Una revisión con solo lectura no cubre el requisito nativo.

## Resultado y cierre

Entrega perfil, ruta, evidencia remota, permisos y brechas con responsable. Solo habilita acciones compatibles con esa evidencia.

## Referencias locales

- [docs/DECISIONS.md](../../../docs/DECISIONS.md)
- [docs/engineering/PROTECTIONS.md](../../../docs/engineering/PROTECTIONS.md)
- [AGENTS.md](../../../AGENTS.md)
