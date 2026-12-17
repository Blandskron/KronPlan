# Contrato para Agentes de IA

Bienvenido a **KronPlan**. Este repositorio sigue una filosofía *Agents-first* y *Human-friendly*. Como agente de IA, debes seguir estrictamente estas reglas.

## 1. Reglas de Arranque

Antes de editar, lee en orden este contrato, [arquitectura](docs/ARCHITECTURE.md)
y [producto](docs/PRODUCT.md). Consulta [CONTRIBUTING.md](CONTRIBUTING.md) y las
guías del evento antes de operar con Git. Limita la lectura al alcance solicitado.

## 2. Flujo de trabajo

1. Identifica el objetivo, las dependencias y los criterios de aceptación en la solicitud o el issue.
2. Implementa una unidad verificable con sus pruebas y documentación de uso.
3. Ejecuta los controles de la sección 6 y revisa el diff.
4. Registra la evidencia en la PR. Informa de resultados y bloqueos al usuario.
   Mantén el seguimiento en GitHub y evita duplicar tareas o historiales en el repositorio.

## 3. Reglas Arquitectónicas y de Desarrollo

- **Simplicidad ante todo**: Elige la opción que mantenga el sistema simple, testeable y fácil de entender.
- **Stack**: Python + Django, PostgreSQL, Redis, Django Channels (WebSockets), HTMX/Alpine (solo si es necesario), HTML/CSS/JS nativo. NO usar frameworks SPA (React, Vue, etc.) a menos que esté documentado en `DECISIONS.md`.
- **Servidor como fuente de verdad**: El backend (Django) decide las validaciones de negocio. El navegador no es la autoridad.
- **Privacidad de Votos**: Crítico. Antes del "reveal", los votos deben ser privados y no enviarse a clientes no autorizados.

## 4. Testing

- Aplica la pirámide de tests: Unit tests (dominio, servicios), Integration tests (ORM, views, websockets), E2E (Playwright para flujos críticos).
- Cobertura esperada: Dominio/Servicios 90%+, General 80%+.
- Test-First en reglas críticas: `cast_vote`, `reveal_round`, `reset_round`, `guest identity`, `authorization`.

## 5. Qué NO hacer

- NO crees archivos históricos de logs o progresos (`conversations.md`, `history.md`, etc.). Git es el historial.
- NO optimices para demostrar complejidad técnica.
- NO agregues dependencias sin justificación.

## 6. Verificación y CI

Antes de decir que una tarea está terminada:

```bash
python -m ruff check .
python -m pytest .
python manage.py check
python manage.py makemigrations --check --dry-run
```

Si tocaste algo que se dibuja en la mesa, además los tests de navegador
(`DJANGO_ALLOW_ASYNC_UNSAFE=true pytest -m e2e`).

`.github/workflows/ci.yml` corre todo eso más `check --deploy` con la configuración real de
producción, el umbral de cobertura (80 %) y el arranque de la imagen Docker. No inventes un
comando de verificación distinto: si CI lo corre, córrelo tú igual.

El flujo de ramas, commits y publicación de versiones está en `CONTRIBUTING.md`.

## 7. Cuándo detenerse

Detente al completar el alcance solicitado o si falta una autorización imprescindible.

## 8. Integración de cambios

Aplica [CONTRIBUTING.md](CONTRIBUTING.md) antes de editar. Verifica tarea, árbol y remoto.
Crea tipo/id-slug desde origin/develop actualizado. Abre PR a develop con squash convencional.
En commits asistidos añade el `Co-authored-by` del asistente que participó y
consérvalo en el squash. Nunca atribuyas coautoría a un asistente que no intervino.
Solo promueve por PR interna develop → main con merge commit. Sincroniza cambios exclusivos
de main por PR inversa. Exige CI verde, conversaciones resueltas y aprobación humana
independiente vigente. Nunca simules revisión, reescribas o borres permanentes ni publiques
una versión o cambies protecciones sin autorización expresa. Verifica el SHA de main antes
de etiquetar. Ante falta de evidencia conserva la PR en borrador.

## 9. Procedimientos Git obligatorios por evento

Aplica el perfil B de BLK-ENG-001 v1.0, anexo A.1, con la excepción de ramas del
[ADR-010](docs/DECISIONS.md). Lee y aplica cada skill correspondiente al evento.
Si el cliente no la descubre, abre directamente el archivo enlazado. Si falta o
contradice una regla superior, detén la acción afectada y comunica la discrepancia.
Antes de integrar aplica tanto pull-request como quality-gates.

| Evento | Procedimiento local |
|---|---|
| Al iniciar cada tarea, tras las lecturas de arranque, o al cambiar políticas | [blandskron-git-governance](.agents/skills/blandskron-git-governance/SKILL.md) |
| Al crear, clonar o migrar el repositorio | [blandskron-git-bootstrap](.agents/skills/blandskron-git-bootstrap/SKILL.md) |
| Antes de editar archivos | [blandskron-git-workflow](.agents/skills/blandskron-git-workflow/SKILL.md) |
| Antes de crear, actualizar o cambiar de rama | [blandskron-git-branching](.agents/skills/blandskron-git-branching/SKILL.md) |
| Antes de cada commit o squash | [blandskron-git-commits](.agents/skills/blandskron-git-commits/SKILL.md) |
| Al abrir, revisar o integrar una PR | [blandskron-git-pull-request](.agents/skills/blandskron-git-pull-request/SKILL.md) |
| Antes de integrar, promover o publicar y al validar una unidad | [blandskron-git-quality-gates](.agents/skills/blandskron-git-quality-gates/SKILL.md) |
| Al preparar versión, tag o despliegue | [blandskron-git-release](.agents/skills/blandskron-git-release/SKILL.md) |
| Al responder a un incidente de producción | [blandskron-git-hotfix](.agents/skills/blandskron-git-hotfix/SKILL.md) |
| Ante regresión o fallo de despliegue | [blandskron-git-rollback](.agents/skills/blandskron-git-rollback/SKILL.md) |
| Tras confirmar un merge y en la revisión semanal | [blandskron-git-hygiene](.agents/skills/blandskron-git-hygiene/SKILL.md) |
| Al cerrar un ciclo, en la revisión mensual o al solicitar una auditoría | [blandskron-git-audit](.agents/skills/blandskron-git-audit/SKILL.md) |

La fuente canónica está en `.agents/skills/`. Codex usa estas rutas directamente.
Para clientes sin descubrimiento nativo, usa esta tabla sin duplicar procedimientos.
El [manifiesto](docs/engineering/skills-manifest.json) identifica el conjunto versionado.
Al modificarlo, revisa el diff de las skills y sus enlaces, incrementa la versión en
`test_skills_manifest.py`, regenera con `python test_skills_manifest.py --write`
y verifica con `python -m pytest test_skills_manifest.py`. La prueba compara la tabla,
los archivos y sus SHA-256 con saltos LF. El descubrimiento nativo se comprueba aparte.
