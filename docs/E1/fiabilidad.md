# Fiabilidad de la captura en E1

**Estado: parcial.** Revisión del 1 de diciembre de 2026. Periodo original del 6 al 13 de noviembre de 2026, ambos inclusive. La [respuesta de Actions conservada](../E3/calidad/evidencia/ejecuciones-corte-2026-12-01.json) contiene las 24 ejecuciones que devolvió la API para este workflow. Las fechas de este apartado corresponden a Ciudad de México y las horas de la tabla se expresan en UTC.

| Fecha | Evidencia de captura programada | Resultado observado |
| --- | --- | --- |
| 6–10 nov. | Sin ejecuciones programadas en el registro consultado | El flujo previo, incorporado en `7fbc504` el 8 de noviembre, tenía un cron mensual para fuentes oficiales. Su ejecución del 8 fue manual. |
| 11 nov. | Sin ejecución programada. El flujo dental diario se introdujo en `fa899df` a las 12:07 local, después de la hora prevista en el cron. | Se registraron cuatro ejecuciones manuales, tres fallidas y una exitosa. |
| 12 nov. | [43297497212](https://github.com/alejandro20050406/trusted-data-lab/actions/runs/43297497212) | Paso de captura dental exitoso, 20:09:50–20:09:55 UTC. |
| 13 nov. | [43496454965](https://github.com/alejandro20050406/trusted-data-lab/actions/runs/43496454965) | Captura dental 19:54:01–19:54:07 UTC e Imdent 19:54:07–19:56:58 UTC. Ambos pasos y la generación de Plata y Oro concluyeron con éxito. |

| Indicador | Método | Resultado y lectura frente a E0 |
| --- | --- | --- |
| Tasa de éxito por ejecución programada observada | Ejecuciones programadas con todas sus fuentes previstas completas / ejecuciones programadas registradas | 2 / 2 = 100 %. Rebasa el 95 % de [E0](../../calidad/objetivos.md) dentro de la muestra de dos ejecuciones. La evidencia cubre dos días y las fuentes previstas cambiaron el 13. |
| Cobertura del calendario requerido | Días con captura programada exitosa / días del 6 al 13 | 2 / 8 = 25 %. Indica el alcance temporal de la evidencia. |
| MTBF | Horas de servicio comprobadas entre recuperaciones y fallas posteriores / número de intervalos completos | No calculable. No hay fallas en la muestra programada de E1 ni observación continua entre ejecuciones. |
| MTTR | Horas desde una falla confirmada hasta la primera recuperación confirmada / incidentes cerrados y documentados | No calculable para el servicio programado. Los intentos manuales agrupan pruebas de puesta en marcha y carecen de la serie de incidentes requerida. |
| Disponibilidad temporal | MTBF / (MTBF + MTTR) | No calculable. El 2 / 2 describe el éxito de ejecución y el 2 / 8 la cobertura del periodo. |

El cálculo excluye ejecuciones manuales, capturas locales y lotes de otras fuentes. El periodo de E1 requiere una bitácora de al menos siete días. Para cerrar ese requisito histórico se necesita una bitácora contemporánea que cubra el periodo faltante. Las ejecuciones posteriores sirven para seguimiento operativo.

## Registro futuro

La captura resiliente escribe `intentos-captura/<ejecución>/bitacora.jsonl` con fuente, número de intento, tiempos UTC, duración monotónica, estado y clase de excepción, cuando existe. El flujo conserva los intentos en el artefacto `intentos-captura-<id>-<intento>`. Prueba local en [test_recoleccion_resiliente.py](../../tests/test_recoleccion_resiliente.py). La disponibilidad del artefacto con este nuevo registro queda pendiente de verificar en Actions.

Vincular cada artefacto con el ID, evento, inicio, fin y conclusión del workflow. Conservar también ejecuciones fallidas, días sin ejecución y cancelaciones. Para cada fuente, abrir el incidente al primer fallo confirmado y cerrarlo en la primera captura completa posterior. Si faltan extremos, tratar el intervalo como censurado. La duración del incidente es una medida operativa desde la detección, condicionada por la frecuencia de observación. Separar incidentes de fuente, indisponibilidad del programador y errores en el procesamiento posterior.
