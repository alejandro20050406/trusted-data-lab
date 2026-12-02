# Evaluación del observatorio y de Oro

Revisión académica local del 1 de diciembre de 2026. Se aplica la lista de ocho características solicitada por el documento base. La edición ISO/IEC 25010:2023 define nueve características. Las valoraciones de esta ficha describen el alcance de las pruebas del proyecto.

## Producto · ISO/IEC 25010

| Característica | Métrica y método | Medición y evidencia | Valoración |
| --- | --- | --- | --- |
| Adecuación funcional | Comprobaciones Python de captura, capas, series y análisis que pasan / ejecutadas | 112/112 en la medición local final. Las suites de `tests/` comprueban entradas, cuarentena y modelos. | Favorable para escenarios cubiertos. |
| Eficiencia de desempeño | Mediana de tres corridas antes y después sobre el mismo Bronce. Comparación de salidas | 699 s → 70 s (−89,9 %), 12/12 salidas idénticas en el [benchmark E3 previo](../E3/optimizacion.md). El [experimento E2](experimento-imdent.md) mide por separado el extractor. | Favorable en los lotes medidos. |
| Compatibilidad | Lectura de CSV y correspondencia de esquema con diccionario | 19/19 columnas documentadas en orden. El paquete se abre con CSV estándar de Python. | Favorable para el intercambio CSV. |
| Capacidad de interacción | Pruebas de navegación y presentación del producto en navegador | 8/8 en Playwright sobre las rutas del observatorio, a 360 y 1 280 px. Se comprobó navegación, lectura de cifras y carga del mapa. Véase [el tablero](../observatorio-E1-E3.md). | Favorable para los escenarios locales. Evaluación humana pendiente. |
| Fiabilidad | Ejecuciones programadas exitosas y días académicos con éxito | E1, 2/2 ejecuciones registradas y 2/8 días en el intervalo 6–13 de noviembre. E3, 12/14 días en la [evaluación del Sello](../E3/sello-tdl.md). | Insuficiente para demostrar fiabilidad histórica continua. E3 queda debajo de su umbral de disponibilidad. |
| Seguridad | Credenciales confirmadas por escaneo y vulnerabilidades conocidas en dependencias resueltas | 0 confirmadas en 82 commits escaneados con Gitleaks. 0 vulnerabilidades conocidas en 77 dependencias Python resueltas con pip-audit. [Seguridad E1](../E1/seguridad.md). | Favorable para el alcance medido. Permisos de credenciales externas pendientes de comprobar. |
| Mantenibilidad | Pruebas unitarias de aplicación, lint y tipos | Primera pasada local, 194/194 Vitest, ESLint y `tsc` exitosos. Los módulos separan captura, transformación, contrato y presentación. | Favorable para los controles ejecutados. |
| Portabilidad | Plataformas con ejecución reproducida | Una plataforma comprobada directamente en esta revisión (Windows, Python local y Node 24). Existen ejecuciones históricas de GitHub Actions y configuración para Linux. | Parcial. Se necesita un resultado remoto del código actual para ampliar el alcance. |

## Datos · ISO/IEC 25012

Se midió el [corte Oro de 3 668 filas](../../datos/publicado/e3/README.md) y se conservó el [resultado numérico](evidencia-calidad-oro.json). Reproducir desde la raíz con `python -m scripts.evaluar_oro_e2`.

| Característica | Métrica y resultado | Valoración y límite |
| --- | --- | --- |
| Exactitud | 3/3 fichas Imdent cotejadas con el HTML, primera fila por tienda con ofertas en Oro. Coincidieron ID, URL, título y precio. | Favorable en muestra dirigida. No estima el error poblacional ni verifica precios vigentes. |
| Completitud | 3 668/3 668 filas Oro con los diez campos comunes del contrato y los campos condicionales. Ofertas requieren URL y precio, filas ISSSTE requieren clave. | Favorable en Oro posterior al filtro. La aceptación del ZIP E1 separado fue 4 178/4 356 ofertas (95,91 %) y 1 579/1 583 catálogos (99,75 %). La aceptación incluye reglas distintas de faltantes. |
| Consistencia | Cero violaciones sobre 3 668 filas. El contrato comprueba llave, fecha, linaje sintáctico y validez de precio y estado por tipo. | Favorable para las reglas del contrato. |
| Credibilidad | Cuatro fuentes declaradas en el corte y huella Bronce comprobada para 3 668/3 668 filas. | La procedencia es verificable. 2 088 ofertas indican disponibilidad no verificada. |
| Actualidad | Ofertas fechadas el 29 de noviembre UTC e ISSSTE el 13 de noviembre UTC. Antigüedad por diferencia de fechas al 1 de diciembre UTC, 2 y 18 días respectivamente. | Fecha conocida, actualización del catálogo y vigencia comercial sin verificar. |
| Trazabilidad | 3 668 rutas-huella coinciden, correspondientes a 41 archivos, cero ausentes. | Favorable para la integridad de Bronce. El cotejo individual de contenido se limita a la muestra indicada. |
| Comprensibilidad | 19/19 columnas coinciden con el diccionario, que explica unidades y estados. | Favorable para la lectura del esquema. |
| Precisión | Precio se registra en MXN según las fichas y sin imputación en Oro. Tres importes coinciden con Bronce en la muestra. | Parcial. Incertidumbre comercial y equivalencia de presentaciones sin medir. |
| Conformidad | CSV UTF-8, cabecera igual al diccionario, esquema registrado en Data Package. | Favorable para esos formatos. No es validación de la licencia ni certificación de la norma. |
| Accesibilidad y disponibilidad | El CSV pudo leerse y sus huellas coinciden en el espacio local. | Verificado en local. Acceso externo y redistribución sujetos a las condiciones de las fuentes. |
| Confidencialidad | El esquema no tiene columnas de nombre de paciente, teléfono o correo. | Parcial. El examen estructural no certifica ausencia de contenido personal dentro de texto libre o en todos los HTML. |
| Portabilidad | El CSV y su diccionario se recorrieron con Python y el ZIP alternativo se abrió con la biblioteca estándar. | Favorable para el caso local. |
| Recuperabilidad y eficiencia | Véanse las pruebas de restauración E1 y el benchmark del flujo en la ficha E3. | Parcial. Hace falta medir restauración fuera de esta máquina con el mismo alcance. |

## Antecedentes normativos

| Norma o familia | Uso en Trusted Data Lab |
| --- | --- |
| ISO/IEC 9126 | Antecedente del modelo de calidad de producto. Su sucesión por ISO/IEC 25010 permite relacionar los términos del temario con características del producto. |
| ISO/IEC 25000, SQuaRE | Familia de requisitos y evaluación. ISO/IEC 25010 orienta las medidas del producto e ISO/IEC 25012 las medidas de los datos estructurados. |
| ISO 9001 | Enfoque de gestión por procesos. El proyecto identifica entradas y salidas, responsables, verificaciones y acciones correctivas para captura, validación, análisis y revisión. |

Referencias oficiales consultadas el 1 de diciembre. [ISO/IEC 25010:2023 e historial de ediciones](https://www.iso.org/standard/78176.html), [ISO/IEC 25012:2008](https://www.iso.org/standard/35736.html), [familia SQuaRE en ISO](https://www.iso.org/files/live/sites/isoorg/files/developing_standards/who_develops_standards/docs/ISO_IEC_JTC%201_SC%207%20Brochure.pdf) e [ISO 9001, comité responsable](https://committee.iso.org/standard/9001).
