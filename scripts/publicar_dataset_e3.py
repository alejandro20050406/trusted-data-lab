"""Empaqueta la capa Oro como dataset publicado (E3).

Toma `oro_inventario.csv` de una corrida del pipeline (o ejecuta una nueva), comprueba el
contrato Oro y escribe en `datos/publicado/e3/`:

- `oro_inventario.csv`: dataset (UTF-8 sin BOM, separador coma);
- `diccionario_datos.csv`: columnas, tipo y descripción;
- `datapackage.json`: metadatos Frictionless Data Package con esquema y licencia;
- `LICENSE.md`, `README.md` y `SHA256SUMS.txt`.

Con `--zip` genera además un ZIP para adjuntarlo a una Release de GitHub.
Si el contrato Oro tiene violaciones o la corrida registró `errores_entrada` (una fuente
que no pudo leerse), no se escribe nada. Solo reemplaza una publicación previa de este
mismo dataset; nunca borra otra carpeta.

Uso:
    python -m scripts.publicar_dataset_e3                 # ejecuta el pipeline y publica
    python -m scripts.publicar_dataset_e3 --desde salida-e1 --zip dist/oro-e3.zip
"""
import argparse
import csv
import datetime as dt
import hashlib
import io
import json
import shutil
import tempfile
import zipfile
from pathlib import Path

from src.contrato_oro import revisar_oro

VERSION = '1.0.0'
NOMBRE = 'trusted-data-lab-oro-insumos-dentales'
TITULO = 'Trusted Data Lab — Capa Oro de insumos dentales (ofertas públicas y catálogo ISSSTE)'
LICENCIA = {'name': 'CC-BY-4.0', 'title': 'Creative Commons Attribution 4.0 International',
            'path': 'https://creativecommons.org/licenses/by/4.0/'}

DICCIONARIO = [
    ('tipo_registro', 'string', 'oferta_comercial (precio observado en una tienda) o catalogo_issste (entrada institucional sin precio).'),
    ('identificador', 'string', 'URL de la oferta, o clave|nivel_atencion en ISSSTE. Único junto con tipo_registro.'),
    ('fuente', 'string', 'imdent_catalogo, tu_universo_dental, dentalink_market o ISSSTE.'),
    ('vendedor', 'string', 'Vendedor identificado en la ficha (solo Dentalink); vacío si no se identifica.'),
    ('tienda_imdent', 'string', 'Tienda de Imdent derivada de la URL; vacío en otras fuentes.'),
    ('producto', 'string', 'Nombre publicado por la fuente, sin modificar salvo espacios.'),
    ('categoria', 'string', 'Categoría textual heurística (regex); sin_clasificar si no coincide. No es clasificación clínica.'),
    ('unidad', 'string', 'Unidad de presentación ISSSTE; vacío en ofertas.'),
    ('nivel_atencion', 'string', 'Nivel de atención ISSSTE tal como lo publica la fuente; vacío en ofertas.'),
    ('nivel_atencion_normalizado', 'string', 'Nivel de atención con una sola grafía (1er Nivel, 2do y 3er Nivel, 1er 2do y 3er Nivel, Clave administrativa interna). ambiguo_revisar si la grafía no permite decidir; vacío en ofertas.'),
    ('precio_observado_mxn', 'number', 'Precio publicado en MXN en la fecha de captura. Vacío en ISSSTE (la fuente no publica precios). No incluye envío ni impuestos no mostrados.'),
    ('disponibilidad', 'string', 'sin_stock si la ficha lo indica; no_verificada en otro caso. No garantiza existencia ni entrega.'),
    ('fecha_utc', 'datetime', 'Fecha y hora UTC de la captura Bronce de la que proviene la fila (ISO 8601).'),
    ('url', 'string', 'URL de la oferta o del archivo ISSSTE.'),
    ('sha256', 'string', 'SHA-256 del archivo Bronce original (HTML o CSV) que respalda la fila.'),
    ('archivo_bronce', 'string', 'Ruta del archivo Bronce dentro del repositorio.'),
    ('registro_origen', 'string', 'Identificador interno: id de tarjeta Imdent, URL, o número de línea del CSV ISSSTE.'),
    ('clave_issste_verificada', 'string', 'Clave ISSSTE solo si una revisión humana exacta y vigente la vincula; en filas ISSSTE, su propia clave.'),
    ('estado_vinculo_issste', 'string', 'exacta_revisada, conflicto_correspondencias, sin_correspondencia o registro_issste.'),
]


# Variantes de escritura observadas en el CSV ISSSTE y su forma única. Solo se unifican
# grafías equivalentes; '3ro y 3er Nivel' no se corrige porque no se puede saber qué quiso decir.
NIVELES = {
    '1er Nivel': '1er Nivel', '1 er Nivel': '1er Nivel',
    '2do y 3er Nivel': '2do y 3er Nivel', '2º y 3er Nivel': '2do y 3er Nivel',
    '2o y 3er Nivel': '2do y 3er Nivel', '2ro y 3er Nivel': '2do y 3er Nivel',
    '1er 2do y 3er Nivel': '1er 2do y 3er Nivel',
    'Clave administrativa interna': 'Clave administrativa interna',
}


def normalizar_nivel(fila):
    if fila['tipo_registro'] != 'catalogo_issste':
        return ''
    return NIVELES.get(fila['nivel_atencion'].strip(), 'ambiguo_revisar')


def leer_oro(desde):
    ruta = desde / 'oro_inventario.csv'
    with ruta.open(encoding='utf-8-sig', newline='') as archivo:
        lector = csv.DictReader(archivo)
        return lector.fieldnames, list(lector)


def escribir_csv(ruta, columnas, filas):
    buffer = io.StringIO(newline='')
    escritor = csv.DictWriter(buffer, fieldnames=columnas, lineterminator='\n')
    escritor.writeheader()
    escritor.writerows(filas)
    ruta.write_text(buffer.getvalue(), encoding='utf-8', newline='\n')


def sha(ruta):
    return hashlib.sha256(ruta.read_bytes()).hexdigest()


def es_publicacion_previa(destino):
    paquete = destino / 'datapackage.json'
    try:
        return json.loads(paquete.read_text(encoding='utf-8')).get('name') == NOMBRE
    except (OSError, ValueError):
        return False


def publicar(desde, destino, zip_destino=None, permitir_errores_entrada=False):
    columnas, filas = leer_oro(desde)
    publicadas = [c for c, _, _ in DICCIONARIO]
    esperadas = [c for c in publicadas if c != 'nivel_atencion_normalizado']
    if columnas != esperadas:
        raise ValueError(f'Columnas de Oro inesperadas: {columnas}')
    violaciones = revisar_oro(filas)
    if violaciones:
        raise ValueError(f'El contrato Oro tiene {len(violaciones)} violaciones; primera: {violaciones[0]}')
    resumen = json.loads((desde / 'resumen.json').read_text(encoding='utf-8')) if (desde / 'resumen.json').exists() else {}
    errores_entrada = resumen.get('errores_entrada') or []
    if errores_entrada and not permitir_errores_entrada:
        # Una fuente que no se pudo leer dejaría el dataset incompleto sin que se note.
        raise ValueError(f'La corrida registró {len(errores_entrada)} errores de entrada; '
                         f'primero: {errores_entrada[0]}. Use --permitir-errores-entrada para publicar así.')
    final = destino
    if final.exists() and not es_publicacion_previa(final):
        raise ValueError(f'{final} existe y no es una publicación previa de este dataset; no se sobrescribe')
    fechas = sorted(f['fecha_utc'] for f in filas if f['tipo_registro'] == 'oferta_comercial')
    # Se escribe en una carpeta temporal hermana y solo al final reemplaza a la anterior.
    destino = final.parent / f'.{final.name}.tmp'
    if destino.exists():
        shutil.rmtree(destino)
    destino.mkdir(parents=True)
    for fila in filas:
        fila['nivel_atencion_normalizado'] = normalizar_nivel(fila)
    escribir_csv(destino / 'oro_inventario.csv', publicadas, filas)
    escribir_csv(destino / 'diccionario_datos.csv', ['columna', 'tipo', 'descripcion'],
                 [dict(columna=c, tipo=t, descripcion=d) for c, t, d in DICCIONARIO])
    conteos = {}
    for fila in filas:
        conteos[fila['tipo_registro']] = conteos.get(fila['tipo_registro'], 0) + 1
    paquete = {
        'name': NOMBRE, 'title': TITULO, 'version': VERSION,
        'description': ('Última oferta válida por URL de insumos dentales en tiendas públicas mexicanas '
                        '(Imdent, Tu Universo Dental, Dentalink Market) y catálogo institucional de insumos '
                        'del ISSSTE, con linaje a la captura original. Ver datasheet en docs/E3/datasheet.md.'),
        'licenses': [LICENCIA],
        'homepage': 'https://github.com/alejandro20050406/trusted-data-lab',
        'created': dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds'),
        'contributors': [{'title': 'Adrián', 'role': 'author'}, {'title': 'Ángel', 'role': 'author'}],
        'keywords': ['insumos dentales', 'precios', 'ISSSTE', 'Colima', 'México', 'linaje de datos'],
        'temporal': {'ofertas_desde': fechas[0] if fechas else None, 'ofertas_hasta': fechas[-1] if fechas else None},
        'sources': [
            {'title': 'Imdent (catálogos de cuatro tiendas)', 'path': 'https://imdent.com'},
            {'title': 'Tu Universo Dental', 'path': 'https://www.tuuniversodental.com.mx'},
            {'title': 'Dentalink Market', 'path': 'https://dentalinkmarket.com'},
            {'title': 'ISSSTE — catálogo de insumos', 'path': next((f['url'] for f in filas if f['tipo_registro'] == 'catalogo_issste'), '')},
        ],
        'resources': [{
            'name': 'oro_inventario', 'path': 'oro_inventario.csv', 'format': 'csv', 'mediatype': 'text/csv',
            'encoding': 'utf-8', 'hash': 'sha256:' + sha(destino / 'oro_inventario.csv'),
            'bytes': (destino / 'oro_inventario.csv').stat().st_size, 'conteos': conteos,
            'schema': {'fields': [{'name': c, 'type': t, 'description': d} for c, t, d in DICCIONARIO],
                       'primaryKey': ['tipo_registro', 'identificador'], 'missingValues': ['']},
        }],
        'pipeline': {'comando': 'python -m src.e1', 'resumen_corrida': {k: resumen.get(k) for k in
                     ('entradas', 'validos', 'cuarentena', 'issste_validos', 'issste_cuarentena', 'oro_filas')},
                     'errores_entrada': errores_entrada},
    }
    (destino / 'datapackage.json').write_text(json.dumps(paquete, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    (destino / 'LICENSE.md').write_text(
        '# Licencia\n\n'
        'La compilación, limpieza, validación y linaje de este dataset se publican bajo '
        '[Creative Commons Atribución 4.0 Internacional (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/deed.es).\n\n'
        'Cita sugerida: Adrián y Ángel (2026). *Trusted Data Lab — Capa Oro de insumos dentales*, '
        f'versión {VERSION}. https://github.com/alejandro20050406/trusted-data-lab\n\n'
        'Los nombres de producto, precios y marcas pertenecen a sus fuentes. CC BY 4.0 cubre el trabajo '
        'propio de compilación; no otorga derechos sobre marcas ni sobre contenido de terceros que no se '
        'incluye (descripciones, imágenes). El catálogo ISSSTE es información gubernamental pública. '
        'Antes de un uso comercial, revise los términos de cada fuente.\n', encoding='utf-8', newline='\n')
    (destino / 'README.md').write_text(
        f'# {TITULO}\n\nVersión {VERSION}. Licencia CC BY 4.0 (ver `LICENSE.md`).\n\n'
        f'- `oro_inventario.csv`: {len(filas)} filas ({conteos.get("oferta_comercial", 0)} ofertas comerciales, '
        f'{conteos.get("catalogo_issste", 0)} entradas ISSSTE).\n'
        '- `diccionario_datos.csv`: descripción de cada columna.\n'
        '- `datapackage.json`: metadatos y esquema (Frictionless Data Package).\n'
        '- `SHA256SUMS.txt`: huellas para verificar la descarga.\n\n'
        'Ficha técnica completa (motivación, composición, recolección, preprocesamiento y usos): '
        '[docs/E3/datasheet.md](../../../docs/E3/datasheet.md).\n\n'
        '**Los precios son observaciones en una fecha, no cotizaciones; no garantizan existencia, '
        'entrega en Colima ni equivalencia entre productos.**\n', encoding='utf-8', newline='\n')
    archivos = sorted(p for p in destino.iterdir() if p.name != 'SHA256SUMS.txt')
    (destino / 'SHA256SUMS.txt').write_text(''.join(f'{sha(p)}  {p.name}\n' for p in archivos), encoding='utf-8', newline='\n')
    if zip_destino:
        zip_destino.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(zip_destino, 'w', zipfile.ZIP_DEFLATED) as comprimido:
            for p in sorted(destino.iterdir()):
                comprimido.write(p, f'{NOMBRE}-{VERSION}/{p.name}')
    if final.exists():
        shutil.rmtree(final)
    destino.rename(final)
    return {'filas': len(filas), 'conteos': conteos, 'destino': str(final)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--desde', type=Path, help='carpeta de salida de `python -m src.e1`; si falta, se ejecuta')
    parser.add_argument('--destino', type=Path, default=Path('datos/publicado/e3'))
    parser.add_argument('--zip', type=Path, help='ruta del ZIP para la Release (opcional)')
    parser.add_argument('--permitir-errores-entrada', action='store_true',
                        help='publica aunque la corrida haya registrado fuentes que no pudo leer')
    args = parser.parse_args()
    if args.desde:
        print(json.dumps(publicar(args.desde, args.destino, args.zip, args.permitir_errores_entrada),
                         ensure_ascii=False, indent=2))
        return
    from src.e1 import ejecutar
    with tempfile.TemporaryDirectory() as temporal:
        salida = Path(temporal) / 'salida'
        ejecutar(Path('datos/bronce/odontologia'), salida,
                 Path('datos/bronce/issste_insumos/20261113T015745409442Z/manifiesto.json'),
                 Path('datos/referencias/correspondencias_issste.csv'), Path('datos/bronce/imd_catalogo'))
        print(json.dumps(publicar(salida, args.destino, args.zip, args.permitir_errores_entrada),
                         ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
