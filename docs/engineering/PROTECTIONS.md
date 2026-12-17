# Protecciones de KronPlan

**Activas desde el 17-12-2026**, con autorización expresa del propietario. Los JSON de
[rulesets](rulesets/) son la fuente del estado aplicado. Cambiarlos en el repositorio no
cambia GitHub: cualquier ajuste remoto necesita otra autorización.

| Ruleset | ID | Ámbito |
|---|---|---|
| KronPlan develop | 29833686 | `refs/heads/develop` |
| KronPlan main | 29833688 | `refs/heads/main` |
| KronPlan immutable releases | 29833681 | `refs/tags/v*`, sin modificar ni borrar |
| KronPlan release managers | 29833683 | `refs/tags/v*`, creación solo por administradores |

Se crearon desactivados, se compararon con estos JSON y se activaron primero las
etiquetas y después las ramas. [CODEOWNERS](../../.github/CODEOWNERS) asigna las rutas
sensibles al propietario y a @blandskron-AI. Para comprobar el estado efectivo:
`gh api repos/Blandskron/KronPlan/rules/branches/develop` y lo mismo para main.

## Revisión independiente

El perfil B requiere una aprobación humana vigente sobre el último SHA, con escritura
y revisión de CODEOWNERS donde corresponda. El propietario confirmó que otra persona
opera @blandskron-AI para revisar cambios. Verificar su independencia y permisos antes
de integrar. Una aprobación automatizada no cumple este requisito.

## Aplicación separada por el mantenedor

1. Repetir la inspección de solo lectura y guardar los valores previos en la solicitud
   de cambio. Detenerse ante reglas nuevas, permisos insuficientes o checks ambiguos.

   ```powershell
   $repo = 'repos/Blandskron/KronPlan'
   gh api "$repo/rulesets" --paginate
   gh api "$repo/collaborators/blandskron-AI/permission" --jq .permission
   foreach ($base in 'main','develop') {
       gh api "$repo/branches/$base" --jq .protected
       gh api "$repo/rules/branches/$base"
       gh api "$repo/codeowners/errors?ref=$base"
   }
   ```

2. Obtener autorización explícita para las cuatro reglas y comprobar en un repositorio
   de prueba que GitHub acepta cada cuerpo y que RepositoryRole 5 designa solo a los
   administradores. Verificar los permisos efectivos antes de habilitar esa excepción.
   Usar la [API de rulesets](https://docs.github.com/en/rest/repos/rules) con el JSON
   correspondiente para crear una regla ausente o actualizar por ID la existente.
   Comparar antes de escribir y omitir las idénticas. Conservar IDs y respuesta leída
   después de cada operación. No sustituir controles ajenos.
3. Aplicar tags.json y tag-creation.json en una ventana sin publicaciones. La excepción
   permite crear v* a administradores, sin permitir modificar ni borrar tags protegidos.
   La autorización de release y validación de procedencia siguen siendo necesarias.
4. Confirmar en una PR lista que el check G4 de revisión independiente se ejecuta
   desde GitHub Actions (15368) junto a CI. Aplicar develop.json y main.json solo
   con ambos checks disponibles. Sin excepciones de rama. Verificar CI estricto,
   una aprobación vigente distinta del último autor del push, revisión de propietarios,
   conversaciones resueltas y bloqueo de borrado y force push. Solo merge en main.
   Develop admite squash para trabajo y merge para sincronizar. El revisor debe verificar
   el método según origen. Mantener desactivado el borrado automático de permanentes.
   Las temporales las borra cleanup.yml tras integrar en develop (ver ADR-011).
5. Con CI estricto, reservar la ventana de promoción hasta sincronizar main → develop
   antes de integrar más trabajo. Si las ramas divergen, pausar y resolver la divergencia
   mediante una rama temporal desde develop que incorpore main y una PR con merge commit
   excepcional documentado para preservar ascendencia. Revalidar las dos bases.

## Evidencia y recuperación

Ejecutar `python -m pytest test_rulesets.py` para el contrato local. Contrastar después
los IDs y campos efectivos mediante GET rulesets/{id} y rules/branches de ambas ramas.
En un entorno aislado comprobar rechazo de push directo, CI fallida, aprobación caducada,
revisión sin escritura, discusión abierta y cambios de tags. Probar también PR aprobada
con CI verde, promoción y sincronización. No crear tags de prueba en KronPlan.
Anotar en la PR actor, SHA, resultados, excepciones y permisos. Si falla una condición,
parar la activación y las promociones. Recuperar la configuración previa únicamente para
los IDs afectados con autorización expresa y volver a consultar reglas efectivas.
Revertir los JSON por Git no revierte la configuración remota.
