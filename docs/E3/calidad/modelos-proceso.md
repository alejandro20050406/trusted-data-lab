# Nuestro proceso frente a los modelos (Calidad 4.4 a 4.6)

Autoevaluación del equipo de dos personas (Adrián y Ángel) contra MoProSoft (NMX-I-059-NYCE) y CMMI, con evidencia del repositorio al 30 de noviembre de 2026. Es una autoevaluación, no una evaluación formal: nadie externo la verificó.

**Escala de capacidad usada** (la de MoProSoft, derivada de ISO/IEC 15504): 0 incompleto, 1 realizado (el proceso logra su propósito), 2 gestionado (se planea, se da seguimiento y sus productos se controlan), 3 establecido (proceso definido y estándar), 4 predecible (medido y controlado con datos), 5 optimizado. Un nivel se otorga solo si hay evidencia de todos sus elementos.

## MoProSoft

MoProSoft tiene tres categorías: Alta Dirección (Gestión de Negocio), Gestión (Gestión de Procesos, de Proyectos y de Recursos) y Operación (Administración de Proyectos Específicos y Desarrollo y Mantenimiento de Software). Para un equipo de dos estudiantes con un solo proyecto, **aplican los dos procesos de Operación**. Los de Alta Dirección y Gestión suponen una organización con varios proyectos, cartera y personal; se dejan fuera y se explica por qué.

| Proceso | ¿Aplica? | Nivel | Evidencia en el repositorio | Lo que falta para el siguiente nivel |
| --- | --- | --- | --- | --- |
| OPE.1 Administración de Proyectos Específicos (APE) | Sí | **1** | Plan por integrante con tareas y dependencias (`docs/sistema-insumos/plan-adrian.md`, `plan-angel.md`); ficha de entrega por etapa (`docs/E0` a `docs/E3/ENTREGA.md`); relatorías; tags `e0` a `e3` en la fecha de cada entrega | Nivel 2: estimar esfuerzo antes de cada tarea y comparar contra lo real; seguimiento periódico registrado (no solo al final); registro de riesgos. Hoy no hay ninguna estimación (ver [retrospectiva PSP](retrospectiva-psp.md)) |
| OPE.2 Desarrollo y Mantenimiento de Software (DMS) | Sí | **1**, con prácticas de nivel 2 | Requisitos trazables a la rúbrica en cada `ENTREGA.md`; diseño de capas Bronce, Plata y Oro; pruebas automáticas (110 Python, más Vitest y Playwright en `consultorio/`); CI en `.github/workflows/`; 14 PR fusionados; registro de defectos con archivo y corrección | Nivel 2 completo: revisión por pares registrada en cada PR (0 revisiones formales en 14 PR), listas de comprobación del Quality Lead, y registro de defectos con fase de inyección y de eliminación |
| GES.2 Gestión de Proyectos | Parcial | 0 | Solo existe un proyecto; no hay cartera que gestionar | No aplica a dos personas con un proyecto |
| GES.1 Gestión de Procesos, GES.3 Gestión de Recursos | No | — | El proceso lo define el curso y los recursos son los dos integrantes | No aplica |
| DIR.1 Gestión de Negocio | No | — | No hay organización ni plan estratégico | No aplica |

## CMMI

En CMMI V2.0 cada área de práctica se evalúa por niveles de práctica (1 inicial, 2 gestionado, 3 definido). Se eligieron las áreas que un equipo de desarrollo de dos personas practica de verdad. Las de nivel organizacional (gestión del proceso organizacional, capacitación, gestión de proveedores, gestión de la continuidad) se excluyen por la misma razón que en MoProSoft.

| Área de práctica | Nivel | Evidencia | Brecha concreta |
| --- | --- | --- | --- |
| Desarrollo y gestión de requisitos (RDM) | 2 | Rúbrica del PDF traducida a tablas «entregable, dónde está, resultado» en cada `ENTREGA.md`; features del cliente mapeadas a tareas en `plan-adrian.md` | Sin matriz de trazabilidad requisito → prueba; los cambios de alcance (por ejemplo, la unidad de análisis E3) solo quedan en la relatoría |
| Planeación (PLAN) | 1 | Planes por integrante, orden por dependencias | Sin estimación de tamaño ni esfuerzo y sin calendario con hitos internos |
| Estimación (EST) | 0 | Ninguna | Registrar `minutos_estimados` antes de cada tarea (plantilla en `calidad/plantilla-tiempo-psp.csv`) |
| Monitoreo y control (MC) | 1 | Relatorías por etapa; registro de tiempo de Ángel en E3 | Sin revisión periódica de avance contra plan; E2 sin registro de tiempo de nadie |
| Gestión de configuración (CM) | 2 | Git con ramas por etapa, PR para fusionar a `main`, tags por entrega, dataset con `SHA256SUMS.txt` y capturas Bronce versionadas con hash | Sin protección de rama ni revisión obligatoria antes de fusionar |
| Verificación y validación (VV) | 2 | Pruebas unitarias y de integración, CI en cada push, contrato Oro antes de publicar, pruebas de rendimiento de la app, verificación contra casos publicados del análisis multivariado | El equipo reportó una entrevista posterior a E0. La validación con el cliente requiere la minuta y evidencia atribuible. [Propuesta](../../E0/propuesta.md) |
| Revisión por pares (PR) | 1 | Revisiones hechas en sesión y descritas en commits (por ejemplo «correcciones de revisión» en el PR 13) | 0 revisiones formales registradas en GitHub en 14 PR; sin listas de comprobación |
| Aseguramiento de calidad del proceso (PQA) | 1 | Metas en `calidad/objetivos.md`; medición del Sello en E3 | Las metas de E0 se midieron por primera vez en E3; no hay auditoría interna del proceso |
| Gestión del desempeño y medición (MPM) | 1 | Benchmark antes y después (`docs/E3/optimizacion.md`), disponibilidad y cobertura medidas por script | Las mediciones no se repiten de forma periódica ni se usan para decidir |

**Nivel de madurez:** el equipo está en **nivel 1 (inicial)**. Varias áreas alcanzan prácticas de nivel 2, pero el nivel 2 de madurez exige todas las áreas del nivel gestionadas, y Estimación y Planeación no lo están.

## Tabla comparativa de modelos

| Modelo | Alcance | Enfoque | Niveles | ¿Certificable? | Cuándo conviene |
| --- | --- | --- | --- | --- | --- |
| ISO 9001:2015 | Cualquier organización y sector | Sistema de gestión de calidad basado en procesos, riesgos y mejora continua (PHVA) | No tiene niveles: se cumple o no | Sí, la organización, por un organismo acreditado | Cuando un cliente exige un sistema de calidad reconocido internacionalmente, sin importar el giro |
| MoProSoft (NMX-I-059-NYCE) | Organizaciones pequeñas y medianas de desarrollo y mantenimiento de software | Nueve procesos en tres categorías (Alta Dirección, Gestión, Operación) | Capacidad por proceso, de 1 a 5 | Sí, en México, mediante NYCE | Pymes mexicanas de software que necesitan un modelo ligero y reconocido localmente, por ejemplo para licitaciones |
| SPICE (ISO/IEC 15504, hoy ISO/IEC 33000) | Evaluación de procesos de cualquier dominio con un modelo de referencia | Marco para medir la capacidad de procesos | Capacidad de 0 a 5 por proceso | Se evalúa, no se certifica la organización | Cuando se quiere medir y comparar la capacidad de procesos concretos; es la base de MoProSoft y Automotive SPICE |
| CMMI V2.0 | Organizaciones de desarrollo, servicios y adquisiciones | Áreas de práctica agrupadas en capacidades | Madurez de 1 a 5 (organización); práctica de 1 a 3 (por área) | Se obtiene una calificación por evaluación SCAMPI/benchmark del CMMI Institute, no un certificado ISO | Empresas medianas y grandes, contratos con gobierno o clientes que piden un nivel de madurez |
| PSP / TSP | Persona (PSP) y equipo pequeño (TSP) | Medición personal de tiempo, tamaño y defectos para estimar y mejorar | Niveles PSP0 a PSP3; TSP sin niveles de madurez | Certificación individual de PSP Developer (SEI) | Equipos pequeños que quieren datos propios para estimar y bajar defectos; es lo que el curso pide en el registro de tiempo y defectos |

## Qué haría falta para subir de nivel

1. **Estimar antes de trabajar.** Cada tarea con `minutos_estimados` en el registro PSP. Desbloquea OPE.1 nivel 2, Planeación y Estimación.
2. **Revisión por pares visible.** Cada PR con una revisión aprobada del otro integrante en GitHub y una lista de comprobación corta. Desbloquea DMS nivel 2 y Revisión por pares.
3. **Fases en el registro de defectos.** `fase_inyeccion` y `fase_eliminacion` (plantilla en `calidad/plantilla-defectos-psp.csv`). Permite calcular el rendimiento de las revisiones.
4. **Medir de forma periódica.** Correr `python -m scripts.medir_sello_tdl` cada semana y guardar el resultado. Convierte las mediciones de E3 en seguimiento.

## Uso de IA

Claude Code redactó el borrador a partir de la evidencia del repositorio. Los niveles asignados son una autoevaluación que el equipo debe revisar y defender.
