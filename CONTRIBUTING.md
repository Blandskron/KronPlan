# Cómo contribuir a KronPlan

## Integración y promoción

Por decisión del propietario, KronPlan mantiene dos ramas permanentes como excepción a
BLK-ENG-001. El mantenedor Blandskron revisará esta adaptación el 15 de marzo de 2027.
Perfil B con al menos una aprobación humana independiente vigente.

1. Identifica la tarea y sus criterios. Comprueba `git status --short`, ejecuta
   `git fetch origin` y crea la rama con `git switch -c feature/kp-42-acceso origin/develop`.
   Preserva cualquier trabajo ajeno. Usa minúsculas ASCII y `tipo/id-slug`, con identificador
   numérico o prefijo alfabético y número separados por guion. Tipos admitidos por
   [CI](.github/scripts/flow.py) son feature, fix, hotfix, docs, refactor, test, chore,
   ci, perf, security y spike.
2. Abre pronto una PR temporal hacia `develop`, en borrador mientras falte evidencia.
   Integra por squash convencional conservando autor y coautorías. Comprueba el SHA integrado,
   las dependencias y la ausencia de trabajo exclusivo antes de limpiar una rama temporal.
3. Promueve por PR desde `develop` del mismo repositorio hacia `main`. Usa merge commit
   para conservar los ancestros del lote y evitar que reaparezca en promociones futuras.
   Verifica la ascendencia y el CI de main. Si main tiene cambios exclusivos, sincroniza
   por PR interna main → develop con merge commit. Evita ciclos de sincronización vacíos.
4. Exige CI verde sobre la versión integrable, conversaciones resueltas y revisión humana
   en todas las rutas. Vuelve a pedir revisión tras cambios materiales. CI valida rutas
   pero la obligatoriedad depende de las protecciones. Prohibidos push directo, force push
   y borrado de permanentes. Ante regresión detén la promoción y prepara un revert por PR.

### Convención de mensajes

[Conventional Commits](https://www.conventionalcommits.org/es/), en español:

```
feat(mesa): repartir las cartas desde el centro del paño
fix(websocket): no perder el voto propio al reconectar en móvil
test(e2e): cubrir el recreo con dos personas
docs(adr): registrar por qué el recreo se cierra solo al revelar
chore(deps): subir Django a 6.1.1
```

El asunto describe el cambio, no el archivo. El cuerpo explica **por qué**, porque el qué ya
está en el diff.

## Antes de abrir el pull request

```bash
python -m ruff check .
python -m pytest .
python manage.py check
python manage.py makemigrations --check --dry-run
```

Y si tocaste la mesa, la baraja, el reveal o cualquier cosa que se dibuje:

```bash
python -m playwright install chromium   # sólo la primera vez
DJANGO_ALLOW_ASYNC_UNSAFE=true python -m pytest -m e2e
```

En PowerShell la última línea es
`$env:DJANGO_ALLOW_ASYNC_UNSAFE = "true"; python -m pytest -m e2e`.

Cobertura: el umbral de CI es 80 % general (90 %+ esperado en dominio/servicios). Si tu cambio la baja, añade los tests en el mismo pull request.

```bash
python -m pytest . --cov --cov-report=term-missing
```

## Reglas que no se negocian

Estas no están abiertas a discusión dentro de un pull request. Si crees que una debería
cambiar, ábrele un issue y quedará como un ADR nuevo en `docs/DECISIONS.md`.

- **El servidor es la autoridad.** El navegador manda intenciones; `rooms/services.py`
  decide. Una regla de negocio en el consumer o en el cliente es un bug, aunque funcione.
- **El voto es privado hasta el reveal.** Ningún payload lleva el voto de otra persona antes
  de que el facilitador revele. Hay tests que lo comprueban con igualdad exacta del payload;
  si te estorban, el problema es el cambio.
- **Sin frameworks SPA.** HTML, CSS y JavaScript nativos. React o Vue entran sólo con un ADR
  aceptado, no con un pull request.
- **Sin dependencias sin justificar.** Si añades una, el pull request explica qué no se puede
  hacer sin ella.
- **Sin archivos de historial.** Nada de `progress.md` ni `conversations.md`. Git es el
  historial.

Los agentes de IA tienen además su propio contrato en [`AGENTS.md`](AGENTS.md).

## Publicar una versión

Requiere autorización expresa de publicación y permisos de escritura.

1. Actualiza `CHANGELOG.md`: mueve lo que hay bajo `## [Sin publicar]` a una sección
   `## [X.Y.Z] - AAAA-MM-DD` y añade el enlace de comparación al final.
2. Sube `version` en `pyproject.toml` al mismo número. El workflow de release compara ambos y
   falla si no coinciden.
3. Promueve por PR develop → main y comprueba el CI verde del SHA exacto de main.
4. Verifica que origin/main sigue en el SHA aprobado tras el fetch y antes de etiquetar.

   ```bash
   git fetch origin
   git tag -a v1.2.0 -m "KronPlan v1.2.0" origin/main
   git push origin v1.2.0
   ```

`.github/workflows/release.yml` corre el CI completo otra vez sobre el tag, verifica que el
tag anotado apunta a un commit de la línea de primeros padres de main, comprueba que el
tag, `pyproject.toml` y el `CHANGELOG.md` dicen lo mismo, y publica la GitHub Release con las
notas del changelog. Un tag por sí solo no publica nada si el CI falla.

Números: `MAYOR` cuando rompes el protocolo WebSocket o la configuración de despliegue,
`MENOR` cuando añades algo, `PARCHE` para arreglos.

## Proteger main y develop

La protección de rama es un ajuste del repositorio, no un archivo, así que no viaja en el
repo. La configuración que corresponde a este flujo, en *Settings → Branches para ambas ramas*:

- Require a pull request before merging (1 aprobación)
- Require status checks to pass → **`CI`** (el job agregador de `ci.yml`; apuntar a ese en
  vez de a los cinco jobs evita tener que mantener la lista a mano)
- Require branches to be up to date before merging
- Require conversation resolution before merging
- Bloquear force push y borrado, invalidar aprobaciones obsoletas y proteger tags de versión.
- Permitir merge commits para promoción y sincronización. Evitar borrado automático de develop.
- Aplicar reglas remotas solo con autorización separada y comprobarlas en GitHub.

## Reportar un fallo de seguridad

No abras un issue. Ver [`SECURITY.md`](SECURITY.md).
