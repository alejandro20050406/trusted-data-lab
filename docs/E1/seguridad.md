# Seguridad, respaldo e integración continua

**Corte: 1 de diciembre de 2026.** Los resultados describen las comprobaciones realizadas en esta revisión y su alcance. El estado histórico de la seguridad al entregar E1 carece de una ejecución fechada equivalente.

## Secretos y dependencias

| Control | Evidencia | Estado |
| --- | --- | --- |
| Historial Git | Gitleaks 8.30.1, binario oficial validado contra SHA-256, ejecutado con `gitleaks git --log-opts=--all --redact=100 .`. Inspeccionó 82 commits. Las cinco coincidencias son asignaciones o referencias de pruebas declaradas en `tests/test_sello_e3.py`, `consultorio/playwright.config.ts` y `consultorio/tests/a01-sesion.test.ts`, en contextos locales construidos para pruebas. Cero credenciales confirmadas dentro del alcance. | Cumplido y verificado para las referencias locales alcanzables y las reglas aplicadas. |
| Árbol de trabajo | Gitleaks se ejecutó sobre una copia temporal de 56 archivos nuevos o modificados de código, workflows, documentación, notebooks y PSP. Una coincidencia revisada correspondió a la prueba del escáner en `test_sello_e3.py`. | Parcial. El muestreo de cambios excluyó datos brutos, dependencias y archivos generados temporalmente. |
| Verificación complementaria | El escáner propio detectó inicialmente como asignación genérica el campo de metadatos `fecha_secretos` del Sello. Se ajustó para clasificar exclusivamente una fecha válida de ese campo en ese documento y se agregó una prueba que mantiene el hallazgo activo cuando el mismo contenido aparece en rutas de configuración. La repetición recorrió 1,376 blobs locales y arrojó cero secretos expuestos en su clasificación, nueve valores de prueba y una fecha de escaneo. | Corrección probada localmente. |
| Dependencias Python | `python -m pip_audit -r requirements-e3.txt --strict --format json`. Pip-audit 2.10.0 resolvió 77 dependencias, sin omisiones ni vulnerabilidades conocidas según la base consultada. `python -m pip check` verificó compatibilidad de la instalación local. E3 incluye los archivos de requisitos de E1, E2 y laboratorio. | Cumplido y verificado para las dependencias resueltas en este entorno. La auditoría cubre Python, con el catálogo de avisos disponible en la fecha de consulta. |

[Gitleaks v8.30.1](https://github.com/gitleaks/gitleaks/releases/tag/v8.30.1) · [pip-audit](https://github.com/pypa/pip-audit).

## Permisos

La consulta REST de configuración de Actions devolvió permiso predeterminado `read` y `can_approve_pull_request_reviews: false`. Los workflows E1, E2 y consultorio declaran `contents: read` y deshabilitan persistencia de credenciales en el checkout. La captura programada declara `contents: write` para el push de Bronce que ya realiza el robot. La escritura queda en su job por el alcance de permisos de Actions. El inventario de permisos efectivos de credenciales externas en plataformas o entornos de producción exige revisión de sus propietarios. [Configuración de permisos de GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#permissions).

## Respaldo y restauración de Bronce

Git conserva las capturas versionadas y sus manifiestos con SHA-256. Los artefactos de Actions respaldan salidas y también intentos fallidos durante 90 días. La [ejecución 46563180795](https://github.com/alejandro20050406/trusted-data-lab/actions/runs/46563180795) listó los artefactos de Bronce, capas e intentos vigentes hasta el 1 de marzo de 2027 según la API.

1. Recuperar desde un commit autorizado con `git archive COMMIT datos/bronce` o desde Actions con `gh run download ID --name NOMBRE --dir DESTINO_NUEVO`. Registrar ID o commit, fecha y alcance. Usar un directorio aislado y permisos acordes con las condiciones de cada fuente.
2. Verificar el SHA-256 de cada archivo indicado por los manifiestos. Contrastar recuentos, estado y fecha. Conservar el artefacto original y la evidencia de restauración.
3. Ejecutar el flujo sobre las copias compatibles con `python -m src.e1 --bronce BRONCE_DENTAL --imd-bronce BRONCE_IMDENT --catalogo MANIFIESTO_ISSSTE --salida SALIDA_NUEVA`. Registrar resultados y conservar las cuarentenas. Archivar los intentos y manifiestos autorizados antes de la caducidad, con retención y control de acceso.

**Verificación real de restauración.** Se descargó el artefacto `odontologia-bronce-43297497212-1` de la [captura del 12 de noviembre](https://github.com/alejandro20050406/trusted-data-lab/actions/runs/43297497212). Los tres archivos (Imdent, Tu Universo Dental y Dentalink Market) constaban con estado `ok` y los tres hashes coincidieron con su manifiesto. La cobertura de esta restauración es un lote. La retención duradera para todos los artefactos queda pendiente de infraestructura y autorización.

## Integración continua

El [workflow E1](../../.github/workflows/e1.yml) está configurado para push, pull request y ejecución manual. Usa Bronce versionado para revisar cada cambio sin nuevas solicitudes a los proveedores. Ejecuta Ruff (errores sintácticos y nombres no definidos), pruebas con cobertura combinada ≥60 %, escaneo de historial y procesamiento completo hasta el contrato Oro. El flujo programado sigue capturando Bronce y produciendo el artefacto de capas después de una captura completa. El commit automático con `GITHUB_TOKEN` queda en el evento programado, sin reactivar los workflows de push. [Eventos de GitHub Actions](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/trigger-a-workflow).

La sintaxis YAML de los cambios y los comandos de la puerta se comprobaron localmente. La ejecución en Actions del nuevo workflow queda pendiente de integración. La consulta de `branches/main` devolvió `protected: false` y ausencia de comprobaciones obligatorias. La consulta de reglas activas de `main` devolvió `[]`.

Una vez que el workflow se ejecute en un PR, un administrador puede activar protección o un ruleset para `main`, exigir PR y la comprobación **Puerta de calidad TDL**, y probar que un PR con un fallo controlado queda bloqueado. Antes de activar la regla, ajustar la escritura de Bronce a una rama de datos prevista o autorizar un actor de automatización específico con alcance mínimo. Verificar después un PR válido y una captura programada. [Reglas de protección de rama](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches).
