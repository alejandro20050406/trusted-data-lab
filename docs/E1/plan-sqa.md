# Plan SQA de Trusted Data Lab

## Propósito, alcance y responsabilidades

El plan cubre captura, Bronce→Plata→Oro, análisis, tablero, paquetes, cambios Git y evidencia de E0 a E3. Se organiza conforme a los apartados de IEEE 730 solicitados en las páginas 15–16 del documento base. Es un plan de proyecto académico. [IEEE 730](https://standards.ieee.org/ieee/730/10854/).

| Rol | Responsabilidad |
| --- | --- |
| Ingeniería de Datos | Inventario de fuentes, permisos, captura, contratos, cuarentena, respaldo y restauración. |
| Análisis Estadístico | Diseño, datos de validación, diagnósticos, interpretación y comprobación de las cifras del tablero. |
| Responsable de calidad de etapa | Revisión cruzada de requisitos, cambios, pruebas y defectos; reúne evidencias y escala bloqueos. Designación registrada en la ficha o relatoría de la etapa. |
| Auditor externo | Registra hallazgos identificados, revisa evidencia de corrección y confirma su cierre. |

## Estándares, métricas y puertas

| Control | Medida y criterio | Frecuencia y evidencia |
| --- | --- | --- |
| Bronce→Plata | Esquema, tipos, rangos, unicidad y reglas de negocio. Capturas sin integridad se registran; filas inválidas quedan en cuarentena. | Cada procesamiento; conservar manifiestos, hashes, resumen y cuarentena. |
| Operación | Éxito programado ≥95 %, completitud de capturas ≥95 % y duplicados posvalidación <2 %, según los denominadores de [E0](../../calidad/objetivos.md). | Observación diaria; revisar bitácora, registro de ejecuciones y diagnóstico previo al filtro. |
| CI | Ruff sin errores seleccionados, pruebas aprobadas, cobertura conjunta de líneas y ramas ≥60 %, cero detecciones de secretos sin resolver, pasa contrato Oro. | Cada push y PR de cambio de código; verificar `Puerta de calidad TDL` y artefacto de cobertura. |
| Supuestos | Evaluar autocorrelación y residuos del pronóstico, estructura y distribución de residuos en el experimento y supuestos multivariados. | Antes de presentar un hallazgo; registrar diagnóstico y usar la inferencia justificada o reservar el resultado. |
| Calidad del producto y los datos | Indicadores de ISO/IEC 25010 e ISO/IEC 25012 según la selección académica, incluyendo denominador y limitaciones. | En E2 y antes de la revisión E3; conservar resultados y evidencia en las fichas. |
| Sello | Los seis criterios se evalúan conjuntamente sobre una referencia identificable con umbrales definidos en [E3](../E3/sello-tdl.md). | Al solicitar el sello y tras renovar el periodo de 14 días. |

## Revisiones, auditorías y pruebas

1. Antes de integrar, quien revisa confronta el cambio con [requerimientos](requerimientos.md), reglas de datos, declaración de fuente y cobertura de pruebas. Si cambia un resultado mostrado, coteja el enunciado con el artefacto de análisis y conserva el corte.
2. Las pruebas unitarias cubren parser, contratos, lógica de análisis y recuperación. Las de integración procesan Bronce y ejercitan cuarentena y exportaciones. Las pruebas de la app comprueban lint, tipos, lógica y flujos de navegador cuando el entorno esté disponible.
3. En E2, ambos equipos intercambian evidencias, registran la matriz de hallazgos y conservan los informes originales. En E3 el responsable vincula correcciones y solicita comprobación del auditor. El [expediente de cierre](../E3/calidad/cierre-auditoria.md) consigna la evidencia disponible.

## Problemas y acciones correctivas

Registrar defectos en las [bitácoras individuales](../../calidad/) con identificador, fecha, fase, efecto, responsable, acción y referencia. Clasificar como crítico un problema que comprometa confidencialidad, integridad, disponibilidad o una conclusión presentada y carezca de control efectivo. Clasificar como mayor uno que impida una función o requisito sustancial. Los menores afectan calidad sin impedir el uso previsto. Mantener estados abierto, en corrección, pendiente de verificar y cerrado. Cerrar con ejecución satisfactoria y enlace, conservando la revisión externa cuando aplique.

## Herramientas y control de versiones

Git y GitHub Actions registran código y cambios; Python, Pandera, unittest, coverage y Ruff verifican el flujo; notebooks conservan análisis; la [operación de captura](../operacion-recoleccion.md) detalla reintentos. Versionar scripts, configuración, hashes y referencias a evidencia. Registrar cita del commit y fecha al preparar una entrega posterior. La rama `main` requiere revisión operativa de sus reglas; el diagnóstico está en [seguridad e integración continua](seguridad.md).

## Riesgos y tratamiento

| Riesgo | Control y verificación |
| --- | --- |
| Capturas incompletas o proveedor no disponible | Reintentos, manifiestos, calendario y alarma por antigüedad; medir sin interpolar observaciones no realizadas. |
| Cambios en acceso o licencias | Revisar condiciones de fuente y registrar fecha; reservar redistribución para material con permiso comprobado. |
| Pérdida de Bronce o caducidad de artefactos | Respaldo del dato autorizado y de sus manifiestos; comprobar restauración e integridad, según [procedimiento](seguridad.md). |
| Estadística aplicada fuera de alcance | Mostrar fecha, método y límites del proxy nacional, comparación transversal y mapa OSM. |
| Ausencia de revisión independiente | Mantener auditoría y reproducción externa como pendientes hasta recibir evidencia trazable. |
