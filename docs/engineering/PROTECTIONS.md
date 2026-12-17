# KP-11 · Protecciones propuestas para KronPlan

**Pendiente de autorización y validación remota.** Los JSON de [rulesets](rulesets/)
describen el estado objetivo. Enviarlos a la API con enforcement activo cambiaría GitHub
inmediatamente. Guardarlos en el repositorio no aplica reglas.

## Condiciones antes de activar

- Inventario inicial del 15-12-2026. Repositorio público personal, main predeterminada,
  main y develop sin protección, sin rulesets ni CODEOWNERS. Squash y merge disponibles,
  borrado automático apagado. Solo el propietario tiene escritura. CI verificado en
  [KP-10](https://github.com/Blandskron/KronPlan/pull/28) con GitHub Actions (15368).
  [CI de develop](https://github.com/Blandskron/KronPlan/actions/runs/49701839507) verde tras integrar KP-10. Comprobar también main y las PR abiertas.
- El 17-12-2026 el propietario declaró que @blandskron-AI lo usa otra persona que revisa
  los cambios por sí misma, y autorizó invitarla con escritura para que su aprobación
  cuente en G4. Antes tenía solo lectura. Comprobar que aceptó la invitación con
  `gh api repos/Blandskron/KronPlan/collaborators/blandskron-AI/permission`. El tipo User
  no demuestra por sí solo revisión humana: si la cuenta pasa a operarla una IA o el
  propietario, retirarle la escritura. Una aprobación automatizada nunca la sustituye.
- Mantener bloqueada la activación hasta comprobar una aprobación válida de ese revisor.
  Para el perfil B se necesita un responsable independiente con escritura.
  Si se exige mantener a todos los revisores en solo lectura, evaluar por decisión aparte
  un check externo de revisión humana del SHA vigente, sin atribuirle validez de CODEOWNER.
  Véanse [revisiones obligatorias](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)
  y [CODEOWNERS](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners).
- Preparar .github/CODEOWNERS en otra PR cuando haya responsables elegibles. Cubrir
  /.github/, /accounts/, /config/, /rooms/services.py, /rooms/consumers.py y
  /rooms/views.py con el propietario y otro responsable habilitado por patrón.
  Comprobar en ambas bases que GitHub reconoce las rutas sin errores y pide revisión
  al abrir una PR no borrador. La opción de revisión por propietarios sola no crea dueños.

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
   La autorización de release y validación de procedencia de KP-10 siguen siendo necesarias.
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
