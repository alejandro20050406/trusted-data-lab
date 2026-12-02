# Solicitud del Sello TDL

## Corte del 2 de diciembre de 2026

**Sello TDL pendiente.** El nuevo corte programado del 18 de noviembre al 1 de diciembre en UTC conserva el fallo del 19. Hay 13/14 días (92.9 %) según la regla histórica de asignación, con una ejecución de asignación ambigua. Incluso al asignarla al día faltante, el corte queda por debajo del umbral. La completitud histórica sigue respaldada para el Oro medido. Auditoría cruzada y reproducción independiente siguen sin acreditarse. [Matriz de los seis criterios](../E4/matriz.md#sello-tdl) · [IDs, alcance y mediciones](../E4/verificacion.md)

## Corte del 1 de diciembre de 2026

**Sello TDL no obtenido.** La disponibilidad medida sigue bajo el umbral. El criterio de hallazgos críticos depende del reporte de auditoría externa y la reproducción independiente requiere identificar y verificar la referencia final.

| Criterio | Umbral | Evidencia del corte |
| --- | --- | --- |
| Disponibilidad de captura | ≥95 % en 14 días | **85.7 % (12/14)** del 17 al 30 de noviembre. Actions registra dos fallos, el 17 y el 19. La ejecución del día 30 completó a las 20:47 hora de Ciudad de México. |
| Completitud del Oro versionado | ≥95 % | **100 % (45,595/45,595 celdas obligatorias y 3,668/3,668 filas)**. Se evaluaron 2,089 ofertas × 12 campos y 1,579 filas ISSSTE × 13 campos. Este denominador mide los campos aplicables después de validar y reducir Oro. |
| Cobertura Python | ≥60 % | **63.12 % combinada** para `src/` y `scripts/` en la corrida local de 112 pruebas. Véase la medición adjunta para denominadores y alcance. |
| Secretos expuestos | 0 | Gitleaks 8.30.1 inspeccionó 82 commits. Las cinco coincidencias históricas resultaron ser valores o referencias de pruebas. El alcance de revisión no incluye credenciales de plataformas externas. |
| Hallazgos críticos abiertos | 0 | **Bloqueado por intervención externa.** Se necesita el informe externo y la verificación del cierre de los hallazgos aplicables. |
| Reproducibilidad independiente | Mismos resultados | **Verificación interna satisfactoria con Bronce fijado:** 21/23 archivos idénticos y dos distintos solo por la fecha de publicación. La verificación por un tercero sobre la referencia final sigue pendiente. |

Evidencias del corte: [ejecuciones de Actions](calidad/evidencia/ejecuciones-corte-2026-12-01.json), [medición estructurada](calidad/evidencia/medicion-corte-2026-12-01.json), [seguridad y respaldo](../E1/seguridad.md), [cierre de auditoría](calidad/cierre-auditoria.md).

Se asigna cada ejecución programada al día de su cron (12:23 UTC), excluyendo las ejecuciones manuales. Esta convención asigna [46563180795](https://github.com/alejandro20050406/trusted-data-lab/actions/runs/46563180795) al 30 de noviembre aunque se inició a las 02:43 UTC del 1 de diciembre. Los días completos anteriores al corte forman el denominador. Un día sin ejecución exitosa cuenta como incumplido. Las ejecuciones programadas informan sobre captura y procesamiento por lote.

El control interno ejecutó un clon limpio del commit local `b4afaa1` con instalación nueva, antes de los cambios locales de esta revisión. El Oro versionado termina el 29 de noviembre en UTC y el regenerado con todo el Bronce del clon llega al 1 de diciembre en UTC. Las mismas 3,668 claves se encontraron en ambas tablas. Los cambios afectan `fecha_utc` y `archivo_bronce` de las 2,089 ofertas, además de 2,088 hashes de origen; no cambiaron las columnas analíticas. El paquete actual requiere identificar el corte de Bronce del que parte. Para comprobar el corte comercial histórico con el código del clon, usar:

```powershell
python -m scripts.verificar_reproducibilidad --bronce-ref 6cf1d72acf52702f1aedc2f767ac07a0515e7132 --salida salida-reproduccion-e3.json
```

Al fijar Bronce, la repetición con clon limpio y entorno virtual nuevo terminó con código 0. Coincidieron exactamente 21 de 23 archivos, incluido `oro_inventario.csv`. `datapackage.json` cambió solo en `created` y `SHA256SUMS.txt` solo en el hash correspondiente. El código y el paquete de referencia eran los versionados en `b4afaa1`. Los cambios locales de documentación de licencia quedan fuera de esa prueba. El resultado interno sirve como evidencia para la reproducción independiente de una futura referencia de entrega.

El cron de captura ya está configurado para continuar diariamente. El 4 de diciembre, con acceso de lectura a Actions, ejecutar `python -m scripts.medir_sello_tdl --salida-ventana docs/E3/calidad/evidencia/ventana-2026-12-04`. El comando guarda por separado la ventana del 20 de noviembre al 3 de diciembre y los IDs que estaban disponibles en la consulta. El criterio necesita 14 éxitos porque 13/14 ≈92.9 %.

## Solicitud anterior · corte del 30 de noviembre de 2026

> Generado por `python -m scripts.medir_sello_tdl` el 2026-11-30. Las cifras salen de las mediciones guardadas en [`calidad/evidencia/`](calidad/evidencia/); no se editan a mano.

## Resultado

**No se solicita el sello como concedido.** No cumplen o no se pueden verificar: disponibilidad, auditoría. La tabla da el valor real de cada criterio y la sección final, el plan para alcanzarlo.

| Criterio | Umbral | Medición real | Comando | Fecha | Veredicto |
| --- | --- | --- | --- | --- | --- |
| Disponibilidad medida de la captura | 95 % en los últimos 14 días | 12 de 14 días con ejecución programada exitosa = 85.7 % (2026-11-16 a 2026-11-29) | `python -m scripts.medir_sello_tdl` (API de Actions vía `gh api`) | 2026-11-30 | **No cumple** |
| Completitud de la capa Oro (ISO/IEC 25012) | 95 % | 100.0 % de celdas obligatorias no vacías (45,595 de 45,595); 100.0 % de filas completas | `python -m scripts.medir_sello_tdl` | 2026-11-30 | **Cumple** |
| Cobertura de pruebas automáticas | 60 % | 70.7 % (líneas y ramas) de `src/` y `scripts/`; 1,874 de 2,583 líneas | `coverage run --branch --source=src,scripts -m unittest discover -s tests` | 2026-11-30 | **Cumple** |
| Secretos expuestos en el repositorio | 0 | 0 en 1,305 blobs del historial completo hasta el commit `6cf1d72`; 9 valores de prueba declarados | `python -m scripts.escanear_secretos` | 2026-11-30 | **Cumple** |
| Hallazgos críticos de auditoría abiertos | 0 | No se recibió reporte de auditoría externa; no hay hallazgos que contar | [cierre-auditoria.md](calidad/cierre-auditoria.md) | 2026-11-30 | **No verificable** |
| Reproducibilidad | Un tercero clona y obtiene los mismos resultados | Clon limpio del commit `6cf1d72`: 21 de 23 archivos con SHA-256 idéntico; `SHA256SUMS.txt`, `datapackage.json` solo difieren en la fecha de publicación (`created`) | `python -m scripts.verificar_reproducibilidad` | 2026-11-30 | **Pendiente: sin tercero** (la repetición fue interna) |

> **Corte del 2 de diciembre (árbol de cierre E4).** Cobertura: 63.59 % de líneas y ramas con `python -m coverage run --branch --source=src,scripts -m unittest discover -s tests` (ver `docs/E4/verificacion-paquete.md`). Reproducibilidad: sigue sin tercero; el kit está en [`REPRODUCIR.md`](../../REPRODUCIR.md). El sello no se considera obtenido mientras falte un criterio.

## Cómo se midió cada criterio

### Disponibilidad

Fuente: API de GitHub Actions para `.github/workflows/captura-bronce.yml`, consultada el 2026-11-30 y guardada en [`ejecuciones_captura.json`](calidad/evidencia/ejecuciones_captura.json). La ventana son los 14 días completos anteriores a la consulta (2026-11-16 a 2026-11-29, UTC); el día de la consulta no cuenta porque su ejecución podía no haber ocurrido.

- **Esperadas:** una por día, porque el cron es diario (`23 12 * * *`). Total: 14.
- **Asignación de día:** GitHub inicia las ejecuciones programadas con horas de retraso (la del 23 de noviembre empezó pasada la medianoche UTC). Cada ejecución se asigna al día de su hora programada: fecha de creación menos 12:23 h.
- **Éxito:** al menos una ejecución programada de ese día con conclusión `success`. Un día sin ejecución cuenta como fallido. Las ejecuciones manuales no cuentan.

| Día programado | Ejecuciones | Conclusión | Exitoso |
| --- | --- | --- | --- |
| 2026-11-16 | 43969365334 | success | sí |
| 2026-11-17 | 44176375324 | failure | no |
| 2026-11-18 | 44394102021 | success | sí |
| 2026-11-19 | 44612703335 | failure | no |
| 2026-11-20 | 44812506962 | success | sí |
| 2026-11-21 | 44941412965 | success | sí |
| 2026-11-22 | 45063139887 | success | sí |
| 2026-11-23 | 45294362024 | success | sí |
| 2026-11-24 | 45502608230 | success | sí |
| 2026-11-25 | 45708054032 | success | sí |
| 2026-11-26 | 45900228629 | success | sí |
| 2026-11-27 | 46070547680 | success | sí |
| 2026-11-28 | 46186054583 | success | sí |
| 2026-11-29 | 46308069258 | success | sí |

### Completitud de la capa Oro

Sobre `datos/publicado/e3/oro_inventario.csv` (3,668 filas). Campos obligatorios: los que [`src/contrato_oro.py`](../../src/contrato_oro.py) exige en toda fila (`tipo_registro`, `identificador`, `fuente`, `producto`, `categoria`, `fecha_utc`, `sha256`, `archivo_bronce`, `registro_origen`, `estado_vinculo_issste`), más `precio_observado_mxn` y `url` en las ofertas comerciales, y `clave_issste_verificada`, `unidad` y `nivel_atencion` en las filas ISSSTE. Las filas ISSSTE no llevan precio por diseño (la fuente no lo publica), así que el precio no se exige ahí. No cuentan los campos opcionales por definición del diccionario (`vendedor`, `tienda_imdent` y los de vínculo en ofertas).

**Límite de esta medición.** Casi todos estos campos son los que el contrato Oro exige antes de publicar, y la publicación se detiene ante una sola violación. Por eso, sobre el dataset publicado, la cifra prácticamente no puede bajar de 100 %: confirma que el contrato se aplicó, no mide cuánto de lo capturado llega completo. Las ofertas que quedaron en cuarentena (sin precio o con estructura ambigua) no entran en este cálculo; su proporción está en `diagnostico_faltantes.csv` de cada corrida.

| Tipo de fila | Campo | Evaluadas | No vacías | Proporción |
| --- | --- | --- | --- | --- |
| catalogo_issste | `archivo_bronce` | 1,579 | 1,579 | 100.0 % |
| catalogo_issste | `categoria` | 1,579 | 1,579 | 100.0 % |
| catalogo_issste | `clave_issste_verificada` | 1,579 | 1,579 | 100.0 % |
| catalogo_issste | `estado_vinculo_issste` | 1,579 | 1,579 | 100.0 % |
| catalogo_issste | `fecha_utc` | 1,579 | 1,579 | 100.0 % |
| catalogo_issste | `fuente` | 1,579 | 1,579 | 100.0 % |
| catalogo_issste | `identificador` | 1,579 | 1,579 | 100.0 % |
| catalogo_issste | `nivel_atencion` | 1,579 | 1,579 | 100.0 % |
| catalogo_issste | `producto` | 1,579 | 1,579 | 100.0 % |
| catalogo_issste | `registro_origen` | 1,579 | 1,579 | 100.0 % |
| catalogo_issste | `sha256` | 1,579 | 1,579 | 100.0 % |
| catalogo_issste | `tipo_registro` | 1,579 | 1,579 | 100.0 % |
| catalogo_issste | `unidad` | 1,579 | 1,579 | 100.0 % |
| oferta_comercial | `archivo_bronce` | 2,089 | 2,089 | 100.0 % |
| oferta_comercial | `categoria` | 2,089 | 2,089 | 100.0 % |
| oferta_comercial | `estado_vinculo_issste` | 2,089 | 2,089 | 100.0 % |
| oferta_comercial | `fecha_utc` | 2,089 | 2,089 | 100.0 % |
| oferta_comercial | `fuente` | 2,089 | 2,089 | 100.0 % |
| oferta_comercial | `identificador` | 2,089 | 2,089 | 100.0 % |
| oferta_comercial | `precio_observado_mxn` | 2,089 | 2,089 | 100.0 % |
| oferta_comercial | `producto` | 2,089 | 2,089 | 100.0 % |
| oferta_comercial | `registro_origen` | 2,089 | 2,089 | 100.0 % |
| oferta_comercial | `sha256` | 2,089 | 2,089 | 100.0 % |
| oferta_comercial | `tipo_registro` | 2,089 | 2,089 | 100.0 % |
| oferta_comercial | `url` | 2,089 | 2,089 | 100.0 % |

### Cobertura de pruebas

`coverage` 7.18.0 con medición de ramas sobre `src/` y `scripts/`; el resultado completo está en [`cobertura.json`](calidad/evidencia/cobertura.json). No se excluyó ningún archivo de esas carpetas. Quedan fuera del alcance la app `consultorio/` (TypeScript, con sus propias pruebas Vitest y Playwright) y los notebooks de `laboratorio/`.

### Secretos

No están instalados `gitleaks` ni `trufflehog`; por decisión del equipo se usó un escáner propio documentado, [`scripts/escanear_secretos.py`](../../scripts/escanear_secretos.py), con reglas del estilo de las de gitleaks (anthropic_key, asignacion_generica, aws_access_key, clave_privada, github_pat, github_token, google_api_key, jwt, neon_password, openai_key, slack_token, stripe_live, url_con_credenciales, asignacion_sin_comillas, archivo_env_versionado). Recorre todos los blobs alcanzables desde cualquier rama o tag (`git rev-list --all --objects`). No imprime valores: reporta regla, archivo, commit y los primeros 8 caracteres del SHA-256 del valor. Los hallazgos en [`secretos.json`](calidad/evidencia/secretos.json) clasificados como «valor de prueba declarado» son credenciales ficticias en archivos de prueba (`consultorio/playwright.config.ts`, `consultorio/tests/a01-sesion.test.ts`, `consultorio/tests/a10-avisos-inventario.test.ts`, `consultorio/tests/d09-d11-tareas.test.ts`, `tests/test_sello_e3.py`), con la palabra «prueba», «e2e» o «test» en el valor, o en la línea dentro de un archivo de prueba. Límite: un escáner por patrones no detecta secretos con formato desconocido.

### Hallazgos de auditoría

El equipo no recibió el reporte de auditoría de otro equipo que pedía la E2. Sin ese reporte no hay hallazgos que cerrar ni contar, y el criterio no se puede verificar. No se reconstruyó un reporte. Ver [cierre-auditoria.md](calidad/cierre-auditoria.md).

### Reproducibilidad

[`scripts/verificar_reproducibilidad.py`](../../scripts/verificar_reproducibilidad.py) clona el commit en una carpeta temporal, crea un entorno virtual nuevo, instala `requirements-e3.txt`, corre `src.e1`, `publicar_dataset_e3`, `analisis_multivariado_e3` y las pruebas, y compara huellas SHA-256 con lo versionado. Resultado detallado en [`reproducibilidad.json`](calidad/evidencia/reproducibilidad.json). Es un clon en la misma máquina (Windows, Python 3.14.3); no prueba otro sistema operativo.

## Plan para los criterios que no cumplen

1. **Disponibilidad (no cumple).** Los dos días fallidos de la ventana son el 17 y el 19 de noviembre, cuando Imdent respondió 502 y 504 y la ejecución terminó en error (los manifiestos Bronce de esos días, como `datos/bronce/odontologia/20261117T210712834787Z/manifiesto.json`, registran «HTTP Error 504: Gateway Time-out»). El 20 de noviembre se agregó la recolección resiliente (`scripts/recoleccion_resiliente.py`, commit `97e847b`), que reintenta las fuentes incompletas; desde entonces todas las ejecuciones programadas de la ventana terminaron bien. El umbral de 95 % en 14 días exige 14 de 14, porque 13 de 14 es 92.9 %. Si la captura no falla del 30 de noviembre al 3 de diciembre, la ventana del 20 de noviembre al 3 de diciembre llegará a 14 de 14; esto es una proyección, no una medición. Para medirlo, correr `python -m scripts.medir_sello_tdl` el 4 de diciembre. Mejora pendiente: la alerta de frescura descrita en [tendencia-observabilidad.md](calidad/tendencia-observabilidad.md).
2. **Hallazgos de auditoría (no verificable).** Pedir el reporte de auditoría de E2 al equipo asignado, registrarlo sin cambios y cerrar cada hallazgo con evidencia, como indica [cierre-auditoria.md](calidad/cierre-auditoria.md). Mientras no exista, el criterio no puede declararse cumplido.
