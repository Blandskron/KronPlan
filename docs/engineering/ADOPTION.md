# Auditoría de adopción de GitFlow

BLK-ENG-001 v1.0, anexo A.1, perfil B y ADR-010. Responsable de auditoría y remediación
en KronPlan: Blandskron. Mantener el informe fechado en la PR, las acciones pendientes
en [PLAN](../../PLAN.md) y los procedimientos en [AGENTS](../../AGENTS.md).

## Reproducir sin modificar el remoto

Desde la raíz con el entorno de desarrollo activo y el árbol limpio, ejecutar
`python -m pytest -v test_adoption.py test_skills_manifest.py test_flow.py test_gates.py test_rulesets.py`.
El clon de A01 prueba el HEAD confirmado. La comparación de manifiesto también examina
la copia de trabajo. Las pruebas usan Git local y datos ficticios. No envían revisiones,
no publican tags y solo eliminan una referencia creada por el propio simulador.

| Criterio | Skill bajo revisión | Evidencia esperada |
|---|---|---|
| A01 | bootstrap | Clon limpio, recuperación del archivo dañado y dos instalaciones idénticas. El inventario A02 conserva divergencia. |
| A02 | governance | A ordinario sin revisión externa, B con aprobación y C de alto riesgo con dos personas distintas, una responsable. |
| A02 | workflow | La tarea parte de origin/develop y preserva el archivo ajeno. |
| A02 | branching | La segunda creación de un nombre existente falla y su SHA se conserva. |
| A02 | commits | Solo se incluye la ruta de trabajo. Se conserva autoría del commit y trailer tras squash. |
| A02 | pull-request | PR simulada a develop con identidad válida. Promoción interna aceptada y fork rechazado. |
| A03 | quality-gates | Fallo real de subproceso impide integrar en el simulador incluso con revisión favorable. |
| A03 | hygiene | Solo se retira una rama integrada, sin cambios exclusivos, protección ni dependencias. Se conserva la abierta y la avanzada. |
| A04 | hotfix | Parche desde tag distinto de main, sin incorporar el cambio aún no desplegado. Propagación por cherry-pick y promoción local. |
| A04 | release | Tag fuera de la línea principal rechazado y candidato anotado de main admitido por flow.py. |
| A04 | rollback | Revert restaura el árbol y conserva el commit fallido como padre. |
| A05 | audit | El resumen descarta checks que terminan después del merge y aprobaciones de otro SHA. |

Los modelos A y C son casos comparativos. El simulador utiliza las funciones de
[flujo](../../.github/scripts/flow.py) y [revisión](../../.github/scripts/gates.py).
Solo B aplica a KronPlan. Las pruebas de Git no certifican las decisiones de un agente,
el despliegue de una imagen ni la recuperación de datos. Antes de recuperar un esquema
incompatible se necesita una prueba específica de restauración.

Complementar A01 con validación YAML de cada SKILL.md, perfil, versión y huellas del
[manifiesto](skills-manifest.json). En un proceso nuevo de Codex sin PDF iniciar sesión
efímera de solo lectura y consultar `skills/list` con recarga forzada desde la raíz.
Exigir las doce rutas canónicas habilitadas. Registrar versiones de cliente, Git y Python.
Si falta acceso, registrar «no verificable». Repetir por cada cliente que se declare compatible.

## Controles efectivos y periodicidad

**Cada semana y después de integrar**, cotejar `git ls-remote --heads --tags origin`,
`git worktree list`, dueño, PR dependientes, SHA revisado, punta actual y cambios exclusivos.
Aplicar la skill hygiene. Revisar al día hábil siguiente las temporales fusionadas,
solicitar revisión a los 7 días sin actividad y acordar resolución a los 14.
Nunca inferir permiso de borrado de un resultado de auditoría.

**Cada mes y al cierre del ciclo**, contrastar las [reglas documentadas](PROTECTIONS.md)
con las efectivas de ambas ramas, tags, permisos, CODEOWNERS, checks y conversaciones.
Registrar si faltan revisores elegibles. Para una ventana UTC de hasta 20 PR, sustituir
las fechas del ejemplo y ejecutar con GitHub CLI autenticada en modo de lectura.

```bash
gh pr list --state merged --search 'merged:2026-12-01..2026-12-16' --limit 20 \
  --json mergedAt,headRefOid,commits,statusCheckRollup,reviews |
  python .github/scripts/audit_pr.py
```

Si se llega al límite, dividir en ventanas disjuntas y comprobar el total. Revisar
conexiones paginadas de GitHub antes de interpretar ausencias. El resumen toma el
último check de cada nombre iniciado antes del merge y exige éxito previo. Contrastar
origen e identidad del check en GitHub. Una aprobación registrada sobre la punta
no acredita independencia humana, permisos o vigencia. Revisar la evidencia manualmente.

- Informar PR trazables, sin evidencia de pruebas, con CI previa, con G4 previo y con
  revisión humana vigente sobre el total integrado. Desglosar controles aún no instalados.
- Medir duración de rama desde creación hasta eliminación solo si hay eventos de ambas.
  Informar aparte la mediana primer commit → merge y el número de tiempos ausentes.
- Medir entrega desde commit hasta despliegue confirmado, fallos por despliegue y tiempo
  desde incidente hasta recuperación. Sin eventos, informar falta de datos y evitar tasas
  con denominador cero.
- Indicar ramas fusionadas vencidas, excepciones, responsable, prioridad y acción.
  Exigir 12/12 capacidades, todos los escenarios y controles aplicables y cero borrados
  inseguros. Una simulación favorable no sustituye las protecciones activas.
