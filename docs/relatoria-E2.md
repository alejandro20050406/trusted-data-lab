# Relatoría de etapa E2

## Objetivo

Incorporar una fuente geoespacial trazable, ejecutar un experimento factorial sobre el extractor y preparar la evaluación de producto y datos.

## Cronología

| Fecha | Responsable o evidencia disponible | Actividad y tiempo |
| --- | --- | --- |
| 20 de noviembre | Equipo, manifiesto de captura | Se capturaron cinco objetos OSM y 6 133 vías. No hay tiempo ni autor individual registrado en PSP. |
| 22 de noviembre | Historial Git | Se integró la primera entrega E2. Horas no registradas. |
| 1 de diciembre | Revisión técnica con Codex | Se ejecutó el experimento local, la unión espacial y las mediciones de calidad. Los tiempos experimentales se conservan por corrida en su evidencia y no corresponden a horas de trabajo. |

## Decisiones y alternativas

- Elegir OSM y acotar la consulta al área urbana del proyecto. DENUE quedó propuesto. La unión con vías mide cercanía en línea recta.
- Elegir el extractor Imdent y las capturas existentes. La campaña de negocio requería acuerdo y datos de participantes.
- Medir calidad de Oro y aceptación de un lote E1 con diferentes denominadores. El descarte de entradas cambia el universo analizado.

## Defectos y correcciones

La instancia inicial de Overpass agotó el plazo y el equipo usó la instancia francesa, según el registro histórico. No se encontró ID de defecto en los registros PSP para esa incidencia. La auditoría cruzada carece de ambos informes y sus resultados siguen pendientes.

## Aprendizajes por materia

- **Ingeniería de Datos.** La proyección UTM permite expresar en metros la distancia entre un objeto y una vía. El muestreo OSM depende de contribuciones de la comunidad.
- **Análisis Estadístico.** Bloquear y aleatorizar permite comparar configuraciones con una sola entrada real reproducida localmente.
- **Calidad en SI.** El cotejo con HTML demuestra exactitud para las fichas muestreadas. La huella del lote permite comprobar integridad a mayor escala.

## Evidencias

[Ficha E2](E2/ENTREGA.md), [mapa y linaje](observatorio-E1-E3.md), [experimento](E2/experimento-imdent.md), [evaluación de calidad](E2/evaluacion-calidad.md) y [auditoría](E2/auditoria-cruzada.md). La [retrospectiva PSP](E3/calidad/retrospectiva-psp.md) registra la cobertura faltante de horas y defectos de E2. La [lista del Quality Lead](E4/estadistica-y-psp.md#psp-y-revisión) requiere evidencia firmada por el equipo.

Claude Code apoyó el flujo geoespacial original. Codex apoyó el experimento posterior al plazo, la unión espacial y las verificaciones.
