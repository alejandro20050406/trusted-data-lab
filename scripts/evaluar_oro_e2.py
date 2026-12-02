"""Mide el corte Oro conservado y la aceptación de un lote E1 por separado."""

import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

from src.catalogo_imdent import extraer_listado
from src.contrato_oro import OBLIGATORIOS, revisar_oro


def medir():
    carpeta = Path('datos/publicado/e3')
    with (carpeta / 'oro_inventario.csv').open(encoding='utf-8', newline='') as archivo:
        lector = csv.DictReader(archivo)
        columnas = lector.fieldnames
        filas = list(lector)
    with (carpeta / 'diccionario_datos.csv').open(encoding='utf-8', newline='') as archivo:
        columnas_documentadas = [fila['columna'] for fila in csv.DictReader(archivo)]
    with ZipFile('capas-e1.zip') as paquete:
        resumen = json.loads(paquete.read('resumen.json'))

    huellas = {}
    por_fuente = Counter(fila['fuente'] for fila in filas)
    fechas = {}
    completas = 0
    coincidencias = 0
    muestra = {}
    for fila in filas:
        ruta = Path(fila['archivo_bronce'])
        if ruta not in huellas:
            huellas[ruta] = hashlib.sha256(ruta.read_bytes()).hexdigest() if ruta.is_file() else None
        coincidencias += huellas[ruta] == fila['sha256']
        requeridos = OBLIGATORIOS + (('url', 'precio_observado_mxn') if fila['tipo_registro'] == 'oferta_comercial'
                                    else ('clave_issste_verificada',))
        completas += all(fila[campo].strip() for campo in requeridos)
        fuente = fila['fuente']
        fechas.setdefault(fuente, []).append(fila['fecha_utc'])
        if fuente == 'imdent_catalogo' and fila['tienda_imdent'] not in muestra and ruta.is_file():
            base = 'https://imdent.com/stores/' + fila['tienda_imdent']
            tarjetas = extraer_listado(ruta.read_text(encoding='utf-8'), base)
            muestra[fila['tienda_imdent']] = {
                'registro_origen': fila['registro_origen'],
                'archivo_bronce': ruta.as_posix(),
                'coincide': any(tarjeta['registro_origen'] == fila['registro_origen']
                                and tarjeta['url'] == fila['url']
                                and tarjeta['producto'] == fila['producto']
                                and tarjeta['precio'] == float(fila['precio_observado_mxn'])
                                for tarjeta in tarjetas),
            }

    return {
        'sha256_csv_oro': hashlib.sha256((carpeta / 'oro_inventario.csv').read_bytes()).hexdigest(),
        'filas_oro': len(filas),
        'filas_por_fuente': dict(por_fuente),
        'filas_completas_obligatorios_condicionales': completas,
        'filas_con_huella_bronce_verificada': coincidencias,
        'archivos_bronce': len(huellas),
        'archivos_bronce_ausentes': sum(huella is None for huella in huellas.values()),
        'reglas_oro_violadas': len(revisar_oro(filas)),
        'columnas_oro': len(columnas),
        'columnas_documentadas_en_orden': columnas == columnas_documentadas,
        'fechas_utc_por_fuente': {fuente: [min(valores), max(valores)] for fuente, valores in fechas.items()},
        'ofertas_disponibilidad_no_verificada': sum(fila['disponibilidad'] == 'no_verificada' for fila in filas),
        'muestra_exactitud_imdent': muestra,
        'lote_e1_separado': {clave: resumen[clave] for clave in (
            'entradas', 'validos', 'cuarentena', 'issste_validos', 'issste_cuarentena')},
    }


if __name__ == '__main__':
    print(json.dumps(medir(), ensure_ascii=True, indent=2, sort_keys=True))
