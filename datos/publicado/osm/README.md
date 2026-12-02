# Cinco consultorios observados en OpenStreetMap

Alcance publicado en el árbol candidato E4. La unidad es un nodo OSM etiquetado como consultorio dental dentro del rectángulo 19.20–19.30 N y 103.78–103.66 O. El lote tiene cinco filas y se consultó el 20 de noviembre de 2026 a las 22:02:57 UTC. La captura usa `out skel geom` y conserva identificadores y geometrías, sin nombres ni etiquetas de contacto. El corte representa lo que devolvió la consulta. La distancia es euclidiana y solo considera las vías incluidas en el rectángulo y en las cinco categorías consultadas. La cobertura y el registro de OSM pueden variar por zona y fecha.

[Descargar paquete](tdl-osm-colima.zip) · [CSV](oro_dentistas_osm.csv) · [Manifiesto](manifiesto.json) · [SHA-256](SHA256SUMS.txt)

© OpenStreetMap contributors. La base derivada se distribuye bajo [Open Data Commons Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/). [Atribución y licencia de OpenStreetMap](https://www.openstreetmap.org/copyright).

## Linaje

La [captura Bronce y su consulta](../../bronce/osm/captura-con-calles-20261120/manifiesto.json) alimentan [la unión reproducible](../../../src/geoespacial_e2.py). El CSV es idéntico al [Oro de E2](../../e2/union-osm/oro_dentistas_osm.csv) en el árbol de trabajo y cada fila conserva la huella de Bronce. La base de datos fuente se puede recuperar del repositorio con la referencia del manifiesto.

## Diccionario

| Campo | Definición |
| --- | --- |
| `identificador`, `registro_origen` | Tipo e identificador estable del nodo en OSM. |
| `latitud`, `longitud` | Coordenadas WGS84 en grados decimales. |
| `fuente`, `url` | OpenStreetMap y punto de acceso Overpass empleado. |
| `fecha_utc` | Instante de consulta en ISO 8601. |
| `archivo_bronce`, `sha256` | Ruta del archivo de origen relativa a la raíz del repositorio y huella SHA-256 de sus bytes. |
| `vias_osm_mas_cercanas` | Identificador de la vía seleccionada por distancia mínima. |
| `distancia_via_m` | Distancia euclidiana a la geometría vial más cercana, en metros. |

## Verificación

Verifica cada entrada de `SHA256SUMS.txt` con SHA-256 y compara `manifiesto.json` con las cinco filas. Para reproducir el linaje, usa el SHA y el manifiesto de Bronce indicados y ejecuta `python -m src.geoespacial_e2 --manifiesto datos/bronce/osm/captura-con-calles-20261120/manifiesto.json --salida salida-osm` desde la raíz del repositorio.
