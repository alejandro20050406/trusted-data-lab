# Retrospectiva PSP, E0 a E3

> Generado por `python -m scripts.retrospectiva_psp` desde `calidad/tiempo-*.csv` y `calidad/defectos-*.csv`, sin modificarlos. Las etapas se asignan por fecha de entrega oficial: E0 hasta el 6 de noviembre, E1 del 7 al 13, E2 del 14 al 23 y E3 del 24 al 30 de noviembre de 2026.

## Qué permiten calcular los registros

Los registros tienen las columnas `fecha, actividad, minutos, descripcion` (tiempo) y `fecha, archivo, defecto, correccion, estado` (defectos). Faltan las columnas que PSP necesita: `fase`, `interrupciones_min`, `minutos_estimados` en tiempo y `fase_eliminacion`, `fase_inyeccion`, `minutos_correccion`, `tipo` en defectos. Por eso:

| Métrica PSP pedida | Estado |
| --- | --- |
| Exactitud de las estimaciones de tiempo | **No calculable.** No se registró ningún tiempo estimado. |
| Defectos inyectados por fase | **No calculable.** No se registró la fase de inyección. |
| Defectos eliminados por fase | **No calculable.** No se registró la fase de eliminación. |
| Rendimiento (yield) de las revisiones | **No calculable.** Requiere saber qué defectos encontró cada revisión y cuáles escaparon. |
| Tiempo y defectos por etapa | Calculado abajo. |

Las estimaciones, fases y revisiones históricas requieren registros contemporáneos.

## Cobertura por persona y etapa

Entre los 8 cruces posibles, 3 tienen tiempo, 4 tienen defectos y 3 tienen ambos tipos de apunte. Un cruce sin apuntes indica una brecha de registro.

## Tiempo registrado por etapa

| Integrante | Etapa | Registros | Minutos | Horas |
| --- | --- | --- | --- | --- |
| Adrián | E0 | 0 | 0 | 0.0 |
| Adrián | E1 | 3 | 105 | 1.8 |
| Adrián | E2 | 0 | 0 | 0.0 |
| Adrián | E3 | 0 | 0 | 0.0 |
| Ángel | E0 | 0 | 0 | 0.0 |
| Ángel | E1 | 2 | 180 | 3.0 |
| Ángel | E2 | 0 | 0 | 0.0 |
| Ángel | E3 | 12 | 695 | 11.6 |

Total registrado: Adrián 105 min, Ángel 875 min.

## Defectos registrados por etapa

«Cerrados» incluye los estados Corregido y Documentado; «abiertos», En revisión. La densidad es defectos por hora registrada en la misma etapa y persona; solo es comparable si el tiempo registrado cubre el trabajo real.

| Integrante | Etapa | Defectos | Cerrados | Abiertos | Defectos por hora |
| --- | --- | --- | --- | --- | --- |
| Adrián | E0 | 0 | 0 | 0 | no calculable (sin tiempo) |
| Adrián | E1 | 3 | 2 | 1 | 1.71 |
| Adrián | E2 | 0 | 0 | 0 | no calculable (sin tiempo) |
| Adrián | E3 | 4 | 3 | 1 | no calculable (sin tiempo) |
| Ángel | E0 | 0 | 0 | 0 | no calculable (sin tiempo) |
| Ángel | E1 | 1 | 1 | 0 | 0.33 |
| Ángel | E2 | 0 | 0 | 0 | no calculable (sin tiempo) |
| Ángel | E3 | 4 | 4 | 0 | 0.35 |

Total: Adrián 7, Ángel 5. Quedan abiertos defectos en: Adrián E1, Adrián E3.

## Actividad en git por etapa (contexto, no es tiempo PSP)

Commits sin merges en `origin/main`, excluidos los del bot de captura. Sirve para ver si el registro de tiempo cubre el trabajo hecho.

| Integrante | Etapa | Commits |
| --- | --- | --- |
| Adrián | E0 | 0 |
| Adrián | E1 | 3 |
| Adrián | E2 | 0 |
| Adrián | E3 | 21 |
| Ángel | E0 | 0 |
| Ángel | E1 | 26 |
| Ángel | E2 | 5 |
| Ángel | E3 | 25 |

## Cómo cambiaron de E0 a E3

- **E0:** 0 min registrados (nadie registró tiempo), 0 defectos y 0 commits.
- **E1:** 285 min registrados (Adrián, Ángel), 4 defectos y 29 commits.
- **E2:** 0 min registrados (nadie registró tiempo), 0 defectos y 5 commits.
- **E3:** 695 min registrados (Ángel), 8 defectos y 46 commits.
- **Lectura:** en E0 no hay registros ni commits fechados antes del 7 de noviembre (el tag `e0` está en un commit del 8). En E2 hay commits pero ningún registro de tiempo ni de defectos: ese trabajo existe en git y no en PSP. En E3 el registro de tiempo de Ángel se vuelve detallado (una fila por tarea, con minutos y alcance) y los defectos de ambos traen archivo, causa y corrección verificable; Adrián registra defectos de E3 pero no tiempo. Ninguna etapa tiene estimaciones. Con estos datos no se puede afirmar que la productividad o la calidad del proceso hayan mejorado; solo que los registros de E3 están mejor documentados que los anteriores.

## Problemas de calidad del propio registro

- `calidad/tiempo-angel.csv` línea 2: fecha «11 de noviembre» no está en ISO 8601
- `calidad/tiempo-angel.csv` línea 3: fecha «12 de noviembre» no está en ISO 8601
- `calidad/defectos-angel.csv` línea 2: fecha «12 de noviembre 2026» no está en ISO 8601

## Formato mínimo para registrar desde ahora

Se agregan plantillas vacías en [`calidad/plantilla-tiempo-psp.csv`](../../../calidad/plantilla-tiempo-psp.csv) y [`calidad/plantilla-defectos-psp.csv`](../../../calidad/plantilla-defectos-psp.csv). Los registros actuales no se modifican.

- Tiempo: asignar un `id_actividad` y registrar la estimación antes de empezar. Anotar minutos netos e interrupciones por separado, fase, fecha ISO 8601 y evidencia. Para cada revisión, asignar `id_revision` y registrar el resultado, incluso si no se detectaron defectos.
- Defectos: asignar un `id_defecto` estable, enlazar actividad y revisión cuando se conozcan, registrar tipo, fases de inyección, detección y eliminación, minutos de corrección, estado y evidencia. Dejar sin valor las fases que no se puedan determinar.

Con eso se calcula: exactitud de estimación = minutos reales / estimados por tarea; defectos inyectados y eliminados por fase; y rendimiento de revisión = defectos eliminados en revisión / (eliminados en revisión + los que escaparon a fases posteriores).

## Uso de IA

Claude Code asistió en la primera versión del script y el informe. Codex asistió en el cálculo de cobertura del cierre E4. Los registros son de cada integrante.
