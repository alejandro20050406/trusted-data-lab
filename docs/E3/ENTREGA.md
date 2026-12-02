# Entrega E3 — Mapa multivariado, calidad y sello

**Proyecto:** Trusted Data Lab — Observatorio de Abastecimiento Inteligente.
**Integrantes:** Adrián y Ángel.
**Objetivo:** optimizar formalmente el pipeline con mejoras medidas y publicar el dataset curado de la capa Oro (Ingeniería de Datos); analizar las tiendas en varias variables a la vez y publicar el mapa de componentes principales en el tablero (Análisis Estadístico); cerrar el ciclo de calidad y presentar la evidencia para el Sello TDL (Calidad).

## Análisis Estadístico (unidad 5)

Documento completo, generado por script: [analisis-multivariado.md](analisis-multivariado.md). Unidad de análisis: ficha de producto con precio de Imdent (2,087); grupos: las tres tiendas que publican precio. La pregunta E3 de E0 (zonas de Colima con DENUE) no tenía datos; el cambio se decidió con el equipo y se documenta.

| Criterio de la rúbrica | Evidencia | Resultado |
| --- | --- | --- |
| Matriz y normalidad multivariada | [`multivariado/`](multivariado/): `correlaciones.csv`, `covarianzas.csv` y sus mapas de calor, `qq_mahalanobis.png` | 5 variables por ficha. Mardia rechaza la normalidad (en conjunto y por tienda); la implementación reproduce el caso publicado de *Iris setosa* |
| Componentes principales | `sedimentacion.png`, `pca_varianza.csv`, `pca_cargas.csv`, `biplot.png` | Variables estandarizadas. CP1 «Índice de precio relativo» y CP2 «Especificidad de la ficha» explican 69.8 %; CP3 «Amplitud del surtido» lleva el acumulado a 89.2 % |
| MANOVA | Sección MANOVA del documento, `anovas_separados.csv` | Wilks 0.656 y Pillai 0.355 (p < 0.0001); Pillai por permutación p = 0.001. Sin `log_surtido`, que depende de la tienda por construcción, Pillai 0.296 y permutación p = 0.001. M de Box rechaza la homogeneidad; se declara y se explica la diferencia con 5 ANOVA (error de familia 22.6 %) |
| Mapa en el tablero | Página pública `/observatorio` de la app ([`page.tsx`](../../consultorio/app/observatorio/page.tsx)), datos en [`mapa-pca.json`](../../consultorio/lib/observatorio/mapa-pca.json) | Mapa CP1-CP2 por tienda con forma distinta por grupo, texto alternativo, tabla e interpretación para el cliente con sus límites. Pruebas Vitest (pasan) y una prueba Playwright a 360 y 1280 px que no se pudo ejecutar localmente porque falta el navegador de Playwright (`npx playwright install`); la página se revisó a mano en escritorio y a 375 px |

```powershell
.\.venv\Scripts\python.exe -m scripts.analisis_multivariado_e3
.\.venv\Scripts\python.exe -m unittest tests.test_multivariado_e3
```

## Calidad (temas 4.3 a 4.7) y Sello TDL

Índice en [calidad/README.md](calidad/README.md).

| Criterio de la rúbrica | Evidencia | Resultado |
| --- | --- | --- |
| Cierre de auditoría | [cierre-auditoria.md](calidad/cierre-auditoria.md) | **No se recibió reporte de auditoría.** No se reconstruyó; no hay hallazgos que cerrar y el criterio queda sin verificar |
| Modelos de proceso | [modelos-proceso.md](calidad/modelos-proceso.md) | MoProSoft OPE.1 y OPE.2 en nivel 1; CMMI nivel de madurez 1 con varias áreas en prácticas de nivel 2; brechas concretas y tabla comparativa de cinco modelos |
| Retrospectiva PSP | [retrospectiva-psp.md](calidad/retrospectiva-psp.md) | Tiempo y defectos por etapa desde los registros reales. Exactitud de estimación, fases y rendimiento de revisión **no calculables**: los registros no tienen esas columnas |
| Tendencias | [tendencia-observabilidad.md](calidad/tendencia-observabilidad.md) | Observabilidad de datos conectada con archivos del repositorio |
| Solicitud del Sello TDL | [sello-tdl.md](sello-tdl.md) | **No se solicita como concedido**: la disponibilidad medida queda por debajo del 95 % y la auditoría no es verificable. Las cifras de cada criterio están en ese documento |

## Ingeniería de Datos (tema 4.2)

| Entregable pedido | Dónde está | Resultado |
| --- | --- | --- |
| Comparativa antes y después: tiempo de ejecución | [optimizacion.md](optimizacion.md), [`benchmark/`](benchmark/) | 699.3 s → 70.5 s (mediana de 3), **−89.9 %** |
| Comparativa antes y después: uso de memoria | Ídem | 249.2 MB → 256.5 MB de pico, +2.9 %. No mejoró; se explica por qué |
| Comparativa antes y después: reducción de errores | Ídem, [`inyeccion_fallas.csv`](benchmark/inyeccion_fallas.csv) | Corridas abortadas por fallas inyectadas: 6 de 9 → **0 de 9**. Niveles ISSSTE sin unificar en el dataset: 30 → 0. Contrato Oro: 0 violaciones |
| Dataset, integridad y condiciones | [`datos/publicado/e3/`](../../datos/publicado/e3/) | `oro_inventario.csv`, 3 668 filas, diccionario, metadatos y huellas. CC BY 4.0 cubre la compilación. Redistribución de los datos de terceros pendiente. [Alternativa sin esas filas](paquete-sin-datos-de-terceros.md). |
| Datasheet for Datasets | [datasheet.md](datasheet.md) | Motivación, composición, recolección, preprocesamiento, usos recomendados y no recomendados, distribución y mantenimiento |
| Ficha de entrega y relatoría | Este archivo y [relatoría E3](../relatoria-E3.md) | |

## Reproducción

En PowerShell, desde la raíz del proyecto y con Python 3.12 o superior:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-e3.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests
.\.venv\Scripts\python.exe -m src.e1 --salida salida-e3
.\.venv\Scripts\python.exe -m scripts.publicar_dataset_e3 --desde salida-e3 --destino salida-e3-dataset --zip salida-e3-dataset.zip
.\.venv\Scripts\python.exe -m scripts.benchmark_e3 --repeticiones 3 --salida salida-e3-benchmark
```

1. En la parte de Ingeniería de Datos las pruebas eran 78, con 19 nuevas en [`tests/test_e3.py`](../../tests/test_e3.py). El trabajo de Análisis Estadístico y Calidad agregó [`tests/test_multivariado_e3.py`](../../tests/test_multivariado_e3.py) y [`tests/test_sello_e3.py`](../../tests/test_sello_e3.py); el total y la cobertura medidos están en [sello-tdl.md](sello-tdl.md).
2. `src.e1` genera Plata y Oro en alrededor de 70 s con las capturas actuales. La carpeta de salida no debe existir.
3. `publicar_dataset_e3` revisa el contrato Oro y escribe el paquete. Si hay una sola violación, falla sin escribir nada. También se niega si `resumen.json` registra `errores_entrada` (una fuente que no se pudo leer); `--permitir-errores-entrada` publica de todos modos y deja los errores en `datapackage.json`. No sobrescribe una carpeta que no sea una publicación previa, y escribe en una carpeta temporal antes de reemplazar. Sin `--desde`, ejecuta el pipeline por su cuenta.
4. `benchmark_e3` repite la comparativa; tarda alrededor de 40 minutos.

Para verificar el dataset descargado, cada archivo debe responder `True`:

```powershell
Get-Content datos\publicado\e3\SHA256SUMS.txt | ForEach-Object { $h, $n = $_ -split '  '; "$n $((Get-FileHash "datos\publicado\e3\$n" -Algorithm SHA256).Hash.ToLower() -eq $h)" }
```

El workflow [`e1.yml`](../../.github/workflows/e1.yml) corre las pruebas, captura, genera las capas y empaqueta el dataset en cada push que modifica código o datos de referencia. El ZIP queda como artefacto `dataset-oro-e3` durante 90 días.

## Qué cambió en el código

- [`src/validacion_lote.py`](../../src/validacion_lote.py): puerta Pandera por lote, con los mismos motivos de cuarentena que la validación fila por fila.
- [`src/catalogo_imdent.py`](../../src/catalogo_imdent.py) y [`src/e1.py`](../../src/e1.py): análisis HTML solo de `<article>` y `<script>`. Además, `src/e1.py` registra manifiestos y fuentes dañados en `errores_entrada` en lugar de abortar.
- [`src/preprocesamiento_e1.py`](../../src/preprocesamiento_e1.py): historial y validación de imputación calculados una sola vez.
- [`src/contrato_oro.py`](../../src/contrato_oro.py): reglas de la capa Oro publicada.
- [`scripts/publicar_dataset_e3.py`](../../scripts/publicar_dataset_e3.py): empaquetado, licencia, metadatos, nivel de atención normalizado y ZIP.
- [`scripts/benchmark_e3.py`](../../scripts/benchmark_e3.py): comparativa, equivalencia de salidas e inyección de fallas.
- [`src/multivariado_e3.py`](../../src/multivariado_e3.py) y [`scripts/analisis_multivariado_e3.py`](../../scripts/analisis_multivariado_e3.py): matriz, Mardia, M de Box, PCA, MANOVA, figuras, documento y JSON del tablero.
- [`consultorio/app/observatorio/page.tsx`](../../consultorio/app/observatorio/page.tsx): página pública con el mapa.
- [`scripts/medir_sello_tdl.py`](../../scripts/medir_sello_tdl.py), [`scripts/escanear_secretos.py`](../../scripts/escanear_secretos.py), [`scripts/verificar_reproducibilidad.py`](../../scripts/verificar_reproducibilidad.py) y [`scripts/retrospectiva_psp.py`](../../scripts/retrospectiva_psp.py): mediciones del Sello y retrospectiva PSP.

## Límites

- Las cifras son de un solo equipo. En otra máquina cambian los tiempos absolutos, no la equivalencia de resultados.
- El dataset es un corte al 29 de noviembre de 2026. La captura diaria sigue agregando Bronce y una nueva versión requiere volver a correr la publicación.
- La licencia CC BY 4.0 cubre la compilación propia. La revisión de [condiciones de las fuentes](../E0/fuentes-y-serie.md) localizó los términos de Imdent y deja pendiente la autorización de redistribución de las tiendas y la licencia aplicable al CSV del ISSSTE.
- Los precios son observaciones en una fecha, no cotizaciones. No hay equivalencias aprobadas entre ofertas y claves ISSSTE.

## Pendiente para la entrega

Consultar la [referencia de entrega](../referencias-entrega-E0-E3.md), la [relatoría E3](../relatoria-E3.md) y el [flujo local y automático del tablero](../observatorio-E1-E3.md). El corte histórico `e3` se conserva.

1. ~~Hacer merge del PR de `trabajo-e3` a `main`~~ (PR 13, fusionado el 29 de noviembre).
2. Si los docentes aceptan una actualización, acordar un nuevo commit o referencia con fecha de actualización y autorización expresa.
3. Una Release con el dataset completo queda pendiente de verificar las condiciones de redistribución y de obtener autorización.
4. Pedir el reporte de auditoría de E2 y cerrarlo según [cierre-auditoria.md](calidad/cierre-auditoria.md).
5. Registrar tiempos y defectos de E3 con las [plantillas PSP](../../calidad/) y volver a correr `python -m scripts.retrospectiva_psp`.
6. Volver a medir la disponibilidad el 4 de diciembre con `python -m scripts.medir_sello_tdl`.
7. Registrar el enlace en el formulario oficial.
