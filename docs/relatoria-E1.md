# Relatoría de etapa E1

## Objetivo

Procesar fuentes de insumos hasta Oro con cuarentena de rechazos y verificar un pronóstico con datos históricos fuera de muestra.

## Cronología

| Fecha | Responsable según registro | Actividad y tiempo |
| --- | --- | --- |
| 11 de noviembre | Adrián | Comparó proveedores de resinas, 45 min. |
| 11 de noviembre | Ángel | Planeación, 60 min. |
| 12 de noviembre | Adrián | Revisó catálogo ISSSTE y captura Bronce, 30 min cada actividad. |
| 12 de noviembre | Ángel | Investigó fuentes, 120 min. |
| 13 y 27 de noviembre | Historial de Git y manifiestos | El día 13 se verificó el flujo remoto de E1. El día 27 se descargó el CSV OCDE. Horas y reparto por persona sin respaldo. |
| 1 de diciembre | Revisión técnica con Codex | Se reprodujeron los cálculos, se actualizó la fuente estadística y se prepararon el tablero y el plan SQA. Sin horas PSP registradas. |

## Decisiones y alternativas

- Usar un esquema de inventario con tipo de registro explícito. Se descartó cruzar catálogos por similitud del nombre, porque faltaba demostrar equivalencia.
- Mantener las estimaciones de precios fuera de Oro. La mediana tuvo MAPE de 137,6 % en una prueba de ocultamiento del lote de referencia.
- Usar el IPC Salud nacional para el pronóstico. Los precios de una canasta dental de Colima requieren una serie aún inexistente en Bronce. La fuente mensual se actualizó con una versión estadística identificada y validación separada.

## Defectos y correcciones

Adrián dejó en revisión la [equivalencia de presentaciones](../calidad/defectos-adrian.csv#L3). Documentó que [ISSSTE carece de precios](../calidad/defectos-adrian.csv#L2) y que la [ficha Imdent corresponde a Ciudad de México](../calidad/defectos-adrian.csv#L4). Ángel registró [fuentes con autenticación](../calidad/defectos-angel.csv#L2). Las filas identifican el defecto en su registro original. El tiempo está por actividad y carece de un identificador común con cada defecto.

## Aprendizajes por materia

- **Ingeniería de Datos.** La cuarentena separó cuatro claves ISSSTE en notación científica y preservó el motivo de rechazo.
- **Análisis Estadístico.** El error fuera de muestra se complementó con diagnósticos de residuos. Un modelo con error bajo puede quedar fuera por autocorrelación.
- **Calidad en SI.** Dos ejecuciones exitosas no documentan fiabilidad continua durante todo el periodo académico. Se necesita la bitácora completa.

## Evidencias

[Ficha E1](E1/ENTREGA.md), [fiabilidad](E1/fiabilidad.md), [notebook histórico](../laboratorio/e1_series.ipynb), [horas de Adrián](../calidad/tiempo-adrian.csv), [horas de Ángel](../calidad/tiempo-angel.csv) y [estabilidad del intervalo](E4/evidencia/estabilidad-intervalo-e1.json). La [lista del Quality Lead](E4/estadistica-y-psp.md#psp-y-revisión) requiere evidencia firmada por el equipo.

Se usó Claude Code en el trabajo original y Codex en la revisión del 1 de diciembre para contrastar evidencia, implementar cambios y ejecutar verificaciones.
