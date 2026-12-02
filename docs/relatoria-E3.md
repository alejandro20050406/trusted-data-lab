# Relatoría de etapa E3

## Objetivo

Comparar al menos tres grupos en varias variables, reproducir las cifras del tablero y verificar los seis criterios del Sello TDL.

## Cronología

| Fecha | Responsable o evidencia disponible | Actividad y tiempo |
| --- | --- | --- |
| 25–30 de noviembre | Ángel, registro PSP | 695 min en 12 actividades de E3, incluidos trabajos de la aplicación. El total no equivale al esfuerzo del observatorio. |
| 29 de noviembre | Equipo, benchmark y Git | Se optimizó la puerta Pandera y el análisis HTML. La mediana del pipeline pasó de 699 a 70 s sobre la misma entrada, con 12 salidas iguales. |
| 30 de noviembre | Equipo, informe E3 | Se realizó el análisis multivariado y se midió el Sello. Adrián registró defectos de E3 sin tiempo asociado. |
| 1 de diciembre | Revisión técnica con Codex | Se repitieron verificaciones, se actualizó el tablero y se precisaron los límites de la licencia. |

## Decisiones y alternativas

- Comparar tres tiendas de Imdent con 2 087 fichas en el corte conservado. La pregunta territorial por zonas requería datos que OSM no cubre.
- Sustentar la comparación con Pillai y permutaciones. Mardia y Box M detectaron incumplimientos de supuestos. La sensibilidad sin la variable de surtido mantuvo la conclusión en ese corte.
- Conservar los resultados del pipeline antes y después e identificar las condiciones para redistribuir el dataset. El diccionario puede empaquetarse sin filas de terceros.

## Defectos y correcciones

Ángel registró en su CSV el costo de validar Pandera fila por fila. Se aplicó la validación por lote conservando los motivos de cuarentena. Las incidencias individuales carecen de ID estable. Los [resultados PSP](E3/calidad/retrospectiva-psp.md) conservan sus estados y separan las revisiones internas de la auditoría cruzada.

## Aprendizajes por materia

- **Ingeniería de Datos.** Redujo el tiempo de procesamiento sobre entradas comparables. El benchmark conserva diferencias de memoria y comportamiento ante entradas inválidas.
- **Análisis Estadístico.** Las diferencias entre tiendas describen ofertas observadas en el corte. La composición de los catálogos y la dependencia entre productos limitan inferencias sobre el mercado.
- **Calidad en SI.** La completitud de Oro no compensa la falta de auditoría y una disponibilidad inferior al umbral. La evidencia actual no permite conceder el Sello.

## Evidencias

[Ficha E3](E3/ENTREGA.md), [benchmark](E3/optimizacion.md), [multivariado](E3/analisis-multivariado.md), [PSP](E3/calidad/retrospectiva-psp.md), [sello](E3/sello-tdl.md), [defectos de Ángel](../calidad/defectos-angel.csv) y [referencias](referencias-entrega-E0-E3.md).

Claude Code apoyó el análisis, el pipeline y la documentación original. Codex apoyó las mediciones y los cambios del 1 de diciembre.
