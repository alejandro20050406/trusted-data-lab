# Preparación de la auditoría cruzada E2

**Bloqueada por intervención externa.** El usuario confirmó durante la revisión del 1 de diciembre que no hay reportes de auditoría cruzada E2. Los documentos de `anti-slop/` registran una revisión interna de la aplicación y los CSV de `calidad/` son registros individuales. El procedimiento quedó preparado para auditar el estado E1 de ambos proyectos y documentar el cierre en E3.

| Comprobación | Evidencia solicitada | Condición de conformidad |
| --- | --- | --- |
| Alcance y versión | URL, etiqueta E1, SHA, fecha y método de reproducción | Los resultados identifican una versión reproducible y el periodo revisado. |
| Calidad de producto | Evaluación ISO/IEC 25010, prueba de las rutas públicas y bitácora | Las ocho características académicas tienen medición, denominador y límites. |
| Calidad de datos | Dataset Oro, diccionario, reglas y muestras Bronce | Se recalculan completitud y consistencia, y se coteja una muestra con Bronce. |
| Fiabilidad y seguridad | Bitácora, resultados redactados de escáneres y restauración de muestra | Las métricas incluyen periodo y alcance. Se comprueban controles sin revelar credenciales. |
| Integración y reproducibilidad | Logs de CI, comandos, dependencias y resultados esperados | Un tercero reproduce una muestra y obtiene los resultados declarados o registra la diferencia. |
| Ética y linaje | Términos, robots, licencias y política de privacidad | Las fuentes y restricciones están identificadas. Una muestra de Oro vuelve a la evidencia Bronce. |

**Criterio de severidad.** Crítico si hay exposición de información protegida, pérdida de integridad sin detección o resultado central inválido con impacto directo. Mayor si falta un control exigido, el incumplimiento se repite o una parte central no puede reproducirse. Menor si la desviación es puntual y el resultado relevante se conserva. Registrar impacto observado y alcance para justificar la clasificación.

| ID | Equipo y versión | Criterio | Evidencia y pasos de comprobación | Impacto y severidad | Recomendación | Responsable | Fecha | Estado y verificación |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Por asignar | | | | | | | | |

**Borrador para enviar previa autorización**

> Hola. Queremos coordinar la auditoría cruzada del proyecto Trusted Data Lab. Para revisar su entrega E1 necesitamos su referencia Git, instrucciones de reproducción y la ubicación de sus evidencias de calidad. Podemos compartir los mismos materiales de nuestro observatorio. ¿Podemos acordar una fecha de intercambio y un formato para los hallazgos con evidencia, severidad y recomendación? Para el cierre E3, les pediríamos confirmar las correcciones de los hallazgos críticos que identifiquen.

Cuando lleguen los informes reales, preservar los originales y registrar cada hallazgo en el [cierre E3](../E3/calidad/cierre-auditoria.md).
