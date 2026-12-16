---
name: blandskron-git-rollback
description: Evalúa y ejecuta una recuperación autorizada ante una regresión o despliegue fallido.
---

# blandskron-git-rollback

## Caso de decisión

Si el código anterior no puede leer datos escritos por la versión actual, detén el redeploy hasta probar la recuperación.

## Entradas y precondiciones

SHA defectuoso, último artefacto saludable con digest, entorno, permisos, métricas de referencia y compatibilidad de datos comprobada.

## Procedimiento

1. Detén promociones afectadas. Identifica cambios de esquema, escrituras posteriores, colas, sesiones y compatibilidad del protocolo WebSocket. Si la migración es incompatible, exige un plan probado de recuperación de datos y responsable antes de ejecutar.
2. Para recuperar el servicio con autorización, verifica digest y vuelve a desplegar el artefacto saludable compatible. Para corregir el historial, prepara en temporal desde origin/develop un `git revert` del cambio identificado y PR con CI. En merges inspecciona padres y diff antes de elegir padre principal. Si el lote no es desplegable sigue la ruta de incidente.
3. Comprueba salud, errores, autenticación, voto privado, reveal y reconexión. Contrasta métricas con la referencia. Si falla la recuperación, detén reintentos y escala al responsable con estado de datos y servicios.

## Límites

No uses reset o force push en permanentes, reviertas migraciones a ciegas ni interpretes un revert de Git como despliegue.

## Resultado y cierre

Registra SHA y digest antes y después, PR, pruebas de humo, datos preservados y acciones pendientes. Cierra solo con servicio y consistencia verificados.

## Referencias locales

- [CONTRIBUTING.md](../../../CONTRIBUTING.md)
- [docs/ARCHITECTURE.md](../../../docs/ARCHITECTURE.md)
- [docs/TESTING.md](../../../docs/TESTING.md)
