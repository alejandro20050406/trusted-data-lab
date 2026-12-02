# Optimización medida del pipeline (E3)

Se compara el pipeline Bronce → Plata → Oro (`python -m src.e1`) antes y después de los cambios de E3. Ambas versiones procesaron los mismos archivos Bronce, en el mismo equipo, con corridas alternadas.

| Elemento | Valor |
| --- | --- |
| Versión anterior | `e74c2da` (punto de partida de E3, igual a `main` al iniciar) |
| Versión posterior | `6be84c8` (rama `trabajo-e3`). Las correcciones de revisión posteriores (recorte de HTML que respeta comentarios, publicación segura) se verificaron con una corrida completa: las 12 salidas siguen idénticas byte a byte |
| Entradas | 18 capturas dentales, 72 capturas de catálogo Imdent (624 páginas) y el catálogo ISSSTE: 34,953 registros comerciales y 1,583 filas institucionales |
| Equipo | Windows 11, Python 3.14.0, AMD Family 25 Model 68 (12 hilos) |
| Repeticiones | 3 por versión, el 29 de noviembre de 2026 |
| Script | [`scripts/benchmark_e3.py`](../../scripts/benchmark_e3.py) |
| Datos crudos | [`benchmark/resultados.json`](benchmark/resultados.json), [`corridas.csv`](benchmark/corridas.csv), [`equivalencia_salidas.csv`](benchmark/equivalencia_salidas.csv), [`inyeccion_fallas.csv`](benchmark/inyeccion_fallas.csv) |

## Resultados

| Métrica | Antes | Después | Cambio |
| --- | ---: | ---: | ---: |
| Tiempo de `ejecutar()`, mediana de 3 | 699.3 s | 70.5 s | **−89.9 %** (9.9 veces más rápido) |
| Tiempo, mínimo–máximo | 698.1–733.2 s | 69.5–86.9 s | |
| Memoria pico del proceso, mediana | 249.2 MB | 256.5 MB | +2.9 % |
| Corridas abortadas con 9 fallas inyectadas | 6 de 9 | **0 de 9** | −6 |
| Escenarios con falla que no producen Oro | 6 de 9 | **0 de 9** | −6 |
| Violaciones del contrato Oro (datos reales) | 0 | 0 | sin cambio |
| Niveles de atención ISSSTE con grafía no unificada en el dataset publicado | 30 filas | 0 (1 marcada `ambiguo_revisar`) | −30 |
| Archivos de salida idénticos | — | 12 de 12 | |

**Los resultados no cambiaron.** Las 12 salidas son idénticas byte a byte. La única diferencia es `resumen.json`, que agrega la clave `errores_entrada`; los valores que ya existían coinciden. Ambas versiones producen 33,439 registros válidos, 1,514 en cuarentena y 3,668 filas en Oro.

**La memoria no mejoró.** El pico se mantuvo en unos 250 MB (+2.9 %). La mayor parte del pico son los datos que el pipeline conserva al mismo tiempo: los 33,439 registros válidos, el DataFrame de Plata y la cuarentena. Los cambios eliminaron objetos temporales (un DataFrame por fila y una página HTML completa por análisis), pero esos objetos se liberaban de inmediato y no determinaban el pico. Reducir la memoria exigiría procesar Plata por partes; no se hizo porque la memoria no limitaba la ejecución.

La tercera corrida posterior (86.9 s) coincidió con otra tarea en el equipo; por eso se usa la mediana.

## Dónde se iba el tiempo y qué se cambió

El perfil con `cProfile` de una muestra (una tienda Imdent, las fichas dentales y el ISSSTE) tardó 92.5 s antes de los cambios. De ese tiempo, 80.6 s eran de Pandera.

| # | Cuello de botella | Cambio | Archivo |
| --- | --- | --- | --- |
| 1 | La puerta Pandera creaba un DataFrame y ejecutaba el esquema completo **por cada registro**: 34,953 comerciales más 1,583 del ISSSTE. | Se valida el lote completo en una sola llamada. Solo las filas que fallan se revalidan solas, para conservar exactamente el mismo motivo de cuarentena. | [`src/validacion_lote.py`](../../src/validacion_lote.py), `src/e1.py`, `src/integracion_oro.py` |
| 2 | Las 1,504 tarjetas sin precio se revalidaban una por una (unos 90 s). | Las filas con las mismas columnas, los mismos tipos y los mismos casos de falla producen el mismo motivo. Se valida una por grupo y el motivo se reutiliza. | `src/validacion_lote.py` |
| 3 | Cada página Imdent (unos 100 KB) se analizaba completa con `html.parser`, aunque solo se leen las tarjetas `<article>`. | Se recortan los `<article>` antes de analizar. Si hay anidamiento o no hay recortes, se analiza la página completa. | [`src/catalogo_imdent.py`](../../src/catalogo_imdent.py) |
| 4 | Las fichas dentales se analizaban completas para leer solo el JSON-LD. | Se analizan solo los elementos `<script>`. | `src/e1.py` |
| 5 | El historial por ficha (31,316 pares) se reconstruía 3 veces con `iterrows`, y la validación de imputación se calculaba 2 veces. | Se calculan una sola vez y se reutilizan; `iterrows` se cambió por `to_dict('records')`. | [`src/preprocesamiento_e1.py`](../../src/preprocesamiento_e1.py) |

## Reducción de errores

**Errores que detenían la corrida.** En la versión anterior, un solo manifiesto con JSON dañado, de versión desconocida o con otra estructura lanzaba una excepción fuera del manejo por registro. Lo mismo pasaba con un catálogo ISSSTE con hash distinto o un CSV de referencias inválido. En todos esos casos la corrida se detenía y no se generaba Plata ni Oro. Ahora el problema se registra en `resumen.json → errores_entrada` y se procesa el resto de Bronce. Si una salida ya existe, la corrida se rechaza al inicio y no después de varios minutos de cómputo.

La prueba de inyección copió una muestra real (una captura dental, una de Imdent, el ISSSTE y las referencias). Sobre esa copia introdujo una falla por escenario y corrió ambas versiones:

| Escenario | Antes | Después |
| --- | --- | --- |
| Control sin fallas | Oro con 1,582 filas | Oro con 1,582 filas |
| HTML Imdent alterado (hash distinto) | Cuarentena, Oro generado | Igual |
| HTML Imdent faltante | Cuarentena, Oro generado | Igual |
| Manifiesto dental con JSON truncado | **Abortó** (`JSONDecodeError`) | Oro generado; error registrado |
| Manifiesto dental que no es lista | **Abortó** (`ValueError`) | Oro generado; error registrado |
| Manifiesto Imdent con JSON truncado | **Abortó** (`JSONDecodeError`) | Oro generado; error registrado |
| Manifiesto Imdent con versión desconocida | **Abortó** (`ValueError`) | Oro generado; error registrado |
| Catálogo ISSSTE con SHA-256 distinto | **Abortó** (`ValueError`) | Oro sin filas ISSSTE (3 filas); error registrado |
| CSV de referencias con columnas inesperadas | **Abortó** (`ValueError`) | Oro sin correspondencias; error registrado |

La puerta de calidad no se relajó. Un catálogo ISSSTE con hash distinto sigue sin usarse; lo que cambió es que ya no impide publicar las ofertas válidas. El problema queda registrado para revisión.

**Errores en el dato publicado.** El contrato Oro ([`src/contrato_oro.py`](../../src/contrato_oro.py)) revisa la salida antes de publicar y no encontró violaciones en ninguna de las dos versiones. La publicación agregó `nivel_atencion_normalizado`, que unifica las 30 filas del ISSSTE que escribían el mismo nivel de otra forma.

## Cómo repetir la medición

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-e3.txt
.\.venv\Scripts\python.exe -m scripts.benchmark_e3 --repeticiones 3 --salida docs/E3/benchmark
```

Tarda alrededor de 40 minutos, casi todo en la versión anterior. `--tracemalloc` agrega una corrida por versión con el pico de memoria asignada por Python; no se usó aquí porque multiplica el tiempo de la versión anterior. Los tiempos dependen del equipo y de las capturas presentes, así que en otra máquina cambian las cifras absolutas, no la equivalencia de las salidas.
## Validación de la configuración de captura elegida en E2

El [ensayo de E2](../E2/experimento-imdent.md) eligió analizar el total anunciado y la paginación en un único DOM filtrado a scripts y enlaces, conservar el recorte de artículos y localizar las tarjetas mediante `find_all`. El extractor usa esta configuración en [`scripts/captura_imdent.py`](../../scripts/captura_imdent.py) y [`src/catalogo_imdent.py`](../../src/catalogo_imdent.py). En comparación, la versión de referencia hacía dos análisis completos para los metadatos y usaba la selección CSS. Los controles de total anunciado, progresión de página y tienda permanecen activos.

El banco usa el mismo lote Bronce que el factorial y vuelve a comprobar el SHA-256 de sus páginas. Cada bloque alterna las configuraciones anterior y posterior en un orden aleatorio determinista (semilla 4435). Se cronometra únicamente el procesamiento serial de la copia HTML, sin red ni pausas de cortesía. El resultado posterior pasa por las funciones que invoca la captura. Cada corrida se compara con la referencia mediante el conteo por página, el total, la paginación y el SHA-256 de la salida estructurada completa. Las mediciones del pipeline Bronce → Plata → Oro se conservan por separado.

| Métrica, 1 de diciembre de 2026 | Antes | Después |
| --- | ---: | ---: |
| Tiempo por lote, mediana de cinco corridas | 8.720 s | 6.122 s |
| Tiempo por lote, mínimo–máximo | 7.192–9.270 s | 4.715–6.910 s |
| Páginas procesadas con error | 0 de 110 | 0 de 110 |
| Tarjetas por corrida | 1,275 | 1,275 |
| Salida con la misma huella estructurada | 5 de 5 | 5 de 5 |

La mediana bajó **29.8 %** y la configuración posterior fue más rápida en los cinco pares. La mediana de las diferencias pareadas fue −2.502 s. El benchmark verifica la equivalencia de la salida para la tienda piloto y el lote archivado. La ganancia sobre la captura en línea puede ser menor porque la descarga y las pausas también consumen tiempo. [Corridas](benchmark-captura/corridas.csv) y [resumen con entorno y huellas](benchmark-captura/resultados.json).

```powershell
python -m pip install -r requirements-lab.txt
python -m scripts.experimento_imdent_e2 comparar --benchmark salida-benchmark-captura
```
