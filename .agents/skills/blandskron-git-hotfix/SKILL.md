---
name: blandskron-git-hotfix
description: Clasifica un incidente de producción y elige una ruta urgente de corrección y propagación.
---

# blandskron-git-hotfix

## Caso de decisión

Si producción ejecuta una versión anterior a main, identifica primero qué cambios adicionales introduciría una promoción normal.

## Entradas y precondiciones

Incidente, impacto, severidad, responsable, entorno y evidencia de versión, SHA y digest realmente desplegados.

## Procedimiento

1. Contrasta despliegue y artefacto con main y develop. Evalúa primero si rollback es seguro para datos y clientes. Contén la promoción afectada. Usa el canal privado de SECURITY.md para incidentes sensibles.
2. Si el lote completo es desplegable, prepara `hotfix/kp-99-sesion` desde origin/develop actualizado, prueba regresión y abre PR urgente a develop y promoción a main. Si hay cambios no aptos, identifica tag desplegado o línea soportada y propone mantenimiento protegido desde ese punto.
3. La ruta de mantenimiento requiere autorización, propietario y compatibilidad aprobada de CI y release antes de usarla. Tras validar el parche y obtener permiso de publicación, verifica humo y propaga por PR a las líneas afectadas. Justifica exclusiones. Ante emergencia autorizada documenta alcance mínimo, motivo, evidencia y restauración de controles. Revisa al día hábil siguiente y completa postmortem.

## Límites

No supongas que main está desplegada, arrastres trabajo no apto, omitas gates ni fusiones una línea antigua completa.

## Resultado y cierre

Entrega severidad, responsable, versión afectada y corregida, PR, evidencia de recuperación y estado de propagación. Declara pendiente lo no demostrado.

## Referencias locales

- [SECURITY.md](../../../SECURITY.md)
- [CONTRIBUTING.md](../../../CONTRIBUTING.md)
- [.github/scripts/flow.py](../../../.github/scripts/flow.py)
- [.github/workflows/release.yml](../../../.github/workflows/release.yml)
