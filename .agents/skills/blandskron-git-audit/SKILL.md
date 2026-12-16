---
name: blandskron-git-audit
description: Audita al cerrar un ciclo, mensualmente o por solicitud la adopción real del estándar y sus skills.
---

# blandskron-git-audit

## Caso de decisión

Si los archivos están instalados pero falta una prueba de descubrimiento en sesión nueva, separa la instalación comprobada del descubrimiento no verificable.

## Entradas y precondiciones

Fecha, alcance, perfil B, BLK-ENG-001 v1.0 y A.1, versiones de agente y skills, permisos y período de medición.

## Procedimiento

1. Contrasta AGENTS, política, workflows y reglas efectivas de ambas ramas y tags con PR, checks, despliegues y permisos. Clasifica cada control como conforme, parcial, incumple, no verificable o no aplica. Identifica responsable, prioridad y remediación. Distingue archivos propuestos de reglas activas.
2. A01 verifica 12 nombres, YAML, enlaces, manifiesto, huellas y descubrimiento en sesión nueva sin PDF. A02 simula ramas y PR en perfiles A, B y C. A03 prueba CI fallida, squash integrado y conservación de ramas protegidas, dependientes o pendientes. A04 prueba en temporales una situación por skill, hotfix desde versión distinta de main, rollback, propagación e instalación repetible.
3. A05 entrega en PR fecha, versiones, comandos, resultados y brechas. Mide duración de ramas, PR sin evidencia, tiempo de entrega, tasa de fallos, recuperación y ramas fusionadas vencidas. Indica período y denominadores. Objetivo de trazabilidad, gates y escenarios obligatorios 100 %, doce capacidades verificadas y cero borrados inseguros.

## Límites

No uses producción para pruebas destructivas ni afirmes descubrimiento o cumplimiento sin evidencia. Registra falta de acceso como no verificable.

## Resultado y cierre

Confirma para cada cierre PR integrada, CI, documentación, versión, higiene o excepción vigente, main saludable y release y rollback aplicables. Conserva pendientes en PLAN y evidencia en PR.

## Referencias locales

- [PLAN.md](../../../PLAN.md)
- [AGENTS.md](../../../AGENTS.md)
- [docs/engineering/PROTECTIONS.md](../../../docs/engineering/PROTECTIONS.md)
- [.github/workflows/ci.yml](../../../.github/workflows/ci.yml)
