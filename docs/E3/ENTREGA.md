# Entrega E3 — Capa Oro, optimización y dataset publicado

**Proyecto:** Trusted Data Lab — Observatorio de Abastecimiento Inteligente.
**Integrantes:** Adrián y Ángel.
**Objetivo:** optimizar formalmente el pipeline con mejoras medidas y publicar el dataset curado de la capa Oro, con su ficha técnica, para que lo usen terceros.

## Entregables

| Entregable pedido | Dónde está | Resultado |
| --- | --- | --- |
| Comparativa antes y después: tiempo de ejecución | [optimizacion.md](optimizacion.md), [`benchmark/`](benchmark/) | 699.3 s → 70.5 s (mediana de 3), **−89.9 %** |
| Comparativa antes y después: uso de memoria | Ídem | 249.2 MB → 256.5 MB de pico, +2.9 %. No mejoró; se explica por qué |
| Comparativa antes y después: reducción de errores | Ídem, [`inyeccion_fallas.csv`](benchmark/inyeccion_fallas.csv) | Corridas abortadas por fallas inyectadas: 6 de 9 → **0 de 9**. Niveles ISSSTE sin unificar en el dataset: 30 → 0. Contrato Oro: 0 violaciones |
| Dataset limpio con licencia abierta | [`datos/publicado/e3/`](../../datos/publicado/e3/) | `oro_inventario.csv`, 3,668 filas, **CC BY 4.0**, con `datapackage.json`, diccionario y `SHA256SUMS.txt` |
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

1. Las pruebas son 78; las 19 nuevas están en [`tests/test_e3.py`](../../tests/test_e3.py).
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

## Límites

- Las cifras son de un solo equipo. En otra máquina cambian los tiempos absolutos, no la equivalencia de resultados.
- El dataset es un corte al 29 de noviembre de 2026. La captura diaria sigue agregando Bronce y una nueva versión requiere volver a correr la publicación.
- La licencia CC BY 4.0 cubre la compilación propia. No se han revisado los términos de uso de las tiendas ni la licencia específica del CSV del ISSSTE. La [datasheet](datasheet.md) lo advierte.
- Los precios son observaciones en una fecha, no cotizaciones. No hay equivalencias aprobadas entre ofertas y claves ISSSTE.

## Pendiente para la entrega

1. Hacer merge del PR de `trabajo-e3` a `main`.
2. Crear el tag `e3` sobre el commit del merge.
3. Crear una Release con ese tag y adjuntar el ZIP del dataset. Se puede generar con el comando de publicación o descargar del artefacto `dataset-oro-e3`.
4. Registrar el enlace en el formulario oficial.
