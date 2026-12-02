# Datasheet — Trusted Data Lab: capa Oro de insumos dentales

Ficha técnica según el formato *Datasheets for Datasets* (Gebru et al., 2021). Describe la versión **1.0.0** publicada en [`datos/publicado/e3/`](../../datos/publicado/e3/). Corte de datos: capturas Bronce del 11 al 29 de noviembre de 2026.

| Dato | Valor |
| --- | --- |
| Archivo principal | `oro_inventario.csv` (UTF-8, coma, 19 columnas, 3,668 filas) |
| Metadatos | `datapackage.json` (Frictionless Data Package), `diccionario_datos.csv` |
| Integridad | `SHA256SUMS.txt` |
| Licencia | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.es); ver límites en [Distribución](#6-distribución) |
| Autores | Adrián y Ángel, Ingeniería de Datos, Instituto Tecnológico de Colima |
| Reproducción | `python -m scripts.publicar_dataset_e3` desde la raíz del repositorio |

## 1. Motivación

**¿Para qué se creó?** Para el Observatorio de Abastecimiento Inteligente, que estudia la compra de insumos de consultorios dentales en Colima. Un consultorio no tiene una vista común de qué se ofrece, a qué precio y en qué fecha. El dataset junta en un esquema la última oferta pública observada de cada producto y el catálogo institucional del ISSSTE, con la evidencia de dónde salió cada fila.

**¿Qué pregunta responde?** Qué insumos se ofrecen en las tiendas capturadas, a qué precio publicado y en qué fecha, y qué claves maneja el catálogo ISSSTE. No responde qué producto comercial equivale a qué clave institucional: esa equivalencia exige revisión humana y todavía no hay ninguna aprobada.

**¿Quién lo creó y con qué financiamiento?** Dos estudiantes, como proyecto académico de la materia Ingeniería de Datos. Sin financiamiento.

## 2. Composición

**¿Qué representa cada fila?** Hay dos tipos, señalados en `tipo_registro`:

| Tipo | Filas | Grano | Precio |
| --- | ---: | --- | --- |
| `oferta_comercial` | 2,089 | Una URL de producto; se conserva su última observación válida | Precio publicado en MXN |
| `catalogo_issste` | 1,579 | Una clave ISSSTE en un nivel de atención | Vacío: la fuente no publica precios |

**Ofertas por fuente.** Imdent aporta 2,087 ofertas de tres tiendas: Depósito Dental Q Narvarte (1,250), DDC Depósito Dental del Caribe (791) y Goldentist (46). Tu Universo Dental y Dentalink Market aportan una ficha cada una. La cuarta tienda de Imdent configurada, Dentac, no aparece: sus 224 tarjetas capturadas no publicaban un precio identificable y quedaron en cuarentena.

**¿Es una muestra?** Sí, y no es aleatoria. Son las tiendas y fichas que el proyecto eligió capturar, todas en línea. Ninguna está en Colima: las tiendas Imdent son depósitos de otras ciudades (por ejemplo, Q Narvarte en la Ciudad de México). El dataset no representa el mercado de Colima ni el mercado nacional.

**Variables.** El [diccionario de datos](../../datos/publicado/e3/diccionario_datos.csv) describe las 19 columnas. Las más usadas:

- `precio_observado_mxn`: mediana 311.94 MXN; mínimo 1 MXN y máximo 280,000 MXN. Hay 39 ofertas de menos de 10 MXN (por ejemplo, pines y ganchos de ortodoncia sueltos) y 12 de más de 50,000 MXN (equipos como láser de diodo o Airflow). Son precios publicados, no errores comprobados.
- `categoria`: heurística por expresiones regulares (16 categorías). Deja sin clasificar 1,376 ofertas (66 %) y 1,254 entradas ISSSTE.
- `fecha_utc`, `url`, `sha256`, `archivo_bronce`, `registro_origen`: linaje hasta el archivo original del repositorio.
- `nivel_atencion` y `nivel_atencion_normalizado`: el primero conserva la grafía de la fuente; el segundo la unifica (ver §4).

**¿Faltan datos?** Sí. El ISSSTE no publica precios. Las ofertas no informan envío, impuestos no mostrados ni existencias: `disponibilidad` vale `sin_stock` en una oferta y `no_verificada` en las demás. Las 1,504 observaciones comerciales sin precio válido no están en el dataset; siguen en la cuarentena del pipeline.

**¿Hay relaciones entre filas?** La llave es `tipo_registro + identificador` y no se repite. `clave_issste_verificada` enlazaría una oferta con una clave ISSSTE, pero hoy está vacía en las 2,089 ofertas (`sin_correspondencia`): ninguna candidata fue aprobada como exacta.

**¿Hay datos personales o sensibles?** No. No hay pacientes, clientes ni personas. `vendedor` es el nombre comercial de un depósito. El módulo clínico del consultorio guarda sus datos en otra base y no alimenta este dataset.

**¿Hay duplicados o ruido?** No hay llaves repetidas. El mismo artículo puede aparecer con URLs distintas en tiendas distintas; son ofertas diferentes. Algunos nombres de producto traen errores de captura de la propia tienda; se conservan tal cual.

## 3. Proceso de recolección

**¿Cómo se obtuvieron?** Con capturadores propios ([`scripts/captura_imdent.py`](../../scripts/captura_imdent.py), [`scripts/captura_dental.py`](../../scripts/captura_dental.py) y [`scripts/captura_insumos.py`](../../scripts/captura_insumos.py)). Revisan `robots.txt` antes de capturar y hacen una pausa de 1.5 s entre páginas, con un límite de 100 páginas por tienda. Guardan el HTML o CSV original sin modificar en `datos/bronce/`, junto con un manifiesto que registra URL, fecha UTC y SHA-256.

**¿Cuándo?** La captura diaria programada en GitHub Actions corre desde el 12 de noviembre de 2026. El historial válido (capa Plata) cubre del 11 al 29 de noviembre de 2026: 16 fechas distintas y 33,439 observaciones. Oro toma la última observación de cada URL, así que las 2,089 ofertas de esta versión tienen fecha del 29 de noviembre de 2026. El catálogo ISSSTE se capturó el 13 de noviembre de 2026.

**¿Hubo fallas?** Sí. Imdent respondió 502 y 504 los días 17 y 19 de noviembre. Esas capturas parciales se conservan como evidencia y sus páginas fallidas están en cuarentena (10 registros). También hubo rechazos 429 en la CI del 27 de noviembre.

**¿Hubo consentimiento?** No aplica, porque no se recolectaron personas. Son páginas comerciales públicas y un archivo de datos abiertos del gobierno. Ver la [declaración de ética](../etica-datos.md).

## 4. Preprocesamiento y limpieza

El pipeline [`src/e1.py`](../../src/e1.py) aplica estos pasos en orden:

1. **Integridad.** Recalcula el SHA-256 de cada archivo y rechaza el que no coincide con su manifiesto.
2. **Extracción.** Las fichas dentales se leen de su JSON-LD `Product`. En Dentalink, el precio individual solo se acepta si título, moneda, vendedor e importe son únicos. Las tarjetas Imdent se aceptan solo con un precio actual en MXN, único y no tachado.
3. **Puerta Pandera.** Valida tipos, URL HTTPS, moneda MXN, fecha con zona horaria y precio finito en el intervalo (0, 1,000,000]. Lo que no pasa va a cuarentena con su motivo; no se corrige ni se imputa.
4. **ISSSTE.** Lee el CSV en Windows-1252 y valida un esquema propio. La clave se conserva como texto. Una clave con nivel de atención duplicado y las 4 claves escritas en notación científica se rechazan.
5. **Reducción a Oro.** Conserva la última observación válida por URL y los registros ISSSTE por clave y nivel, en un esquema común.
6. **Contrato Oro** ([`src/contrato_oro.py`](../../src/contrato_oro.py)). Exige llave única, campos obligatorios, SHA-256 válido, fecha con zona, precio en rango para ofertas y ningún precio en filas ISSSTE. Si una sola fila falla, no se publica nada. Esta versión tiene 0 violaciones.
7. **Normalización de nivel de atención** (solo en la publicación). El CSV ISSSTE escribe el mismo nivel de varias formas: `1 er Nivel`, `2º y 3er Nivel`, `2o y 3er Nivel`, `2ro y 3er Nivel`. Se unifican 30 filas en `nivel_atencion_normalizado`. La fila con `3ro y 3er Nivel` no se corrige porque no se puede saber qué quiso decir; queda como `ambiguo_revisar`. `nivel_atencion` conserva siempre el texto original.

**¿Qué no se hizo?** Las estimaciones de precios faltantes de E1 no entran al dataset, porque no son precios publicados y su MAPE de validación fue de 137.6 %. Tampoco se incluyen las escalas Min-Max y Z-Score, las marcas IQR ni los precios suavizados.

**¿Se conservan los datos crudos?** Sí. Bronce (HTML, CSV y manifiestos), Plata y las cuarentenas se reconstruyen desde el repositorio con `python -m src.e1`. Cada fila de Oro apunta a su archivo Bronce mediante `archivo_bronce` y `sha256`.

## 5. Usos

**Usos recomendados:**

- Explorar qué insumos ofrecen las tiendas capturadas y en qué rangos de precio, citando siempre la fecha.
- Practicar limpieza, linaje y validación con datos reales trazables.
- Usarlo como punto de partida para revisar a mano correspondencias entre productos comerciales y claves ISSSTE.
- Comparar el contenido del catálogo ISSSTE entre niveles de atención.

**Usos no recomendados:**

- **Decisiones de compra o cotizaciones.** Los precios son de una fecha, no incluyen envío ni impuestos y no garantizan existencia.
- **Afirmar disponibilidad o entrega en Colima.** Ninguna tienda capturada está en el estado.
- **Calcular el precio de una clave ISSSTE** a partir de una oferta con nombre parecido. No hay equivalencias aprobadas.
- **Promediar precios por categoría como si fueran productos equivalentes.** La categoría es heurística y mezcla marcas, tamaños y presentaciones.
- **Pronosticar con este corte.** Oro guarda una sola observación por URL; para series de tiempo se requiere Plata, y 16 fechas no bastan.
- **Representar el mercado mexicano.** Son tres tiendas Imdent con presencia en línea y dos fichas sueltas.

**Riesgos.** Un tercero podría leer un precio bajo como precio vigente. Cada fila trae su fecha y la licencia advierte que no es una cotización.

## 6. Distribución

- Se distribuye en el repositorio público [trusted-data-lab](https://github.com/alejandro20050406/trusted-data-lab), carpeta `datos/publicado/e3/`, y como ZIP adjunto a la Release del tag `e3`.
- **Licencia.** CC BY 4.0 cubre el trabajo propio de compilación, limpieza, validación y linaje. Los nombres de producto, las marcas y los precios pertenecen a sus fuentes. No se redistribuyen descripciones ni imágenes de las tiendas.
- **Redistribución pendiente.** Se localizaron los términos de Imdent. Siguen sin confirmarse las condiciones de redistribución de los tres catálogos comerciales y la licencia específica del CSV ISSSTE. El metadato `compilationLicense` cubre el trabajo propio. Véase la [revisión de fuentes](../E0/fuentes-y-serie.md) y la [alternativa sin filas de terceros](paquete-sin-datos-de-terceros.md).

- **Nueva evidencia ISSSTE.** Una ficha secundaria identifica el mismo CSV y reproduce Libre Uso MX. La ficha oficial del recurso respondió 403 y la licencia CC BY 4.0 consignada en el manifiesto sigue sin corroboración directa. Véanse los enlaces y la atribución sugerida en la [revisión de fuentes](../E0/fuentes-y-serie.md).
- Cita sugerida: Adrián y Ángel (2026). *Trusted Data Lab — Capa Oro de insumos dentales*, versión 1.0.0.

## 7. Mantenimiento

- Los autores lo mantienen durante el semestre agosto–diciembre de 2026. Los errores se reportan como *issues* en el repositorio.
- La captura diaria sigue agregando Bronce. Una nueva versión se genera con `python -m scripts.publicar_dataset_e3`, que vuelve a correr el pipeline y el contrato Oro. Cada versión cambia `version` en `datapackage.json` y las huellas de `SHA256SUMS.txt`.
- Las versiones anteriores quedan en el historial de Git y en sus Releases.
- No se planea mantenerlo después del curso. Si eso cambia, se avisará en el README del repositorio.

## Referencia

Gebru, T., Morgenstern, J., Vecchione, B., Wortman Vaughan, J., Wallach, H., Daumé III, H. y Crawford, K. (2021). Datasheets for Datasets. *Communications of the ACM*, 64(12), 86–92. https://doi.org/10.1145/3458723
