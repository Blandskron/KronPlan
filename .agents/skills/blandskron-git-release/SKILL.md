---
name: blandskron-git-release
description: Prepara una versión, etiqueta o despliegue y verifica su procedencia y autorización.
---

# blandskron-git-release

## Caso de decisión

Si el tag apunta a un segundo padre de una promoción, recházalo aunque el commit sea alcanzable desde main.

## Entradas y precondiciones

Versión, SHA aprobado, CI verde, responsable, autorización explícita para cada publicación y rollback probado.

## Procedimiento

1. Usa SemVer. Incrementa mayor por ruptura de protocolo o configuración, menor por funcionalidad compatible y parche por corrección. Alinea pyproject.toml y CHANGELOG.md mediante PR de trabajo y promoción. Comprueba notas con `.github/scripts/release_notes.py` según release.yml.
2. Tras `git fetch origin` contrasta SHA aprobado y `git rev-parse origin/main`, historial de primeros padres y CI de ese SHA. Verifica ausencia del tag local y remoto. Con autorización crea tag anotado o firmado sobre el SHA exacto, comprueba su destino y publica solo ese tag. El push dispara Release.
3. Comprueba validación de origen, versión, notas y CI del tag. Registra pipeline, SHA, digest y notas. Construye una vez, promueve el mismo artefacto inmutable con aprobaciones de entorno y prueba de humo. En líneas R autorizadas documenta dueño, fin de soporte y propagación. Si la ruta difiere de flow.py requiere adaptación aprobada previa.

## Límites

No publiques desde una temporal, reemplaces versiones o tags, ni confundas merge, tag, release y despliegue. Ante fallo detén promociones y aplica rollback.

## Resultado y cierre

Entrega estado por etapa, enlaces, digest y resultado de humo. Si solo se pidió preparar, termina con el candidato verificable sin publicar.

## Referencias locales

- [CONTRIBUTING.md](../../../CONTRIBUTING.md)
- [CHANGELOG.md](../../../CHANGELOG.md)
- [pyproject.toml](../../../pyproject.toml)
- [.github/workflows/release.yml](../../../.github/workflows/release.yml)
- [.github/scripts/flow.py](../../../.github/scripts/flow.py)
