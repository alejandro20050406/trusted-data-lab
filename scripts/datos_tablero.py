"""Prepara los archivos estáticos trazables del pronóstico y del mapa OSM."""
import argparse
import csv
import hashlib
import json
import shutil
from pathlib import Path


OBSERVATORIO = Path('consultorio/lib/observatorio')
PUBLICO = Path('consultorio/public/observatorio')


def leer_json(ruta):
    return json.loads(ruta.read_text(encoding='utf-8'))


def escribir_json(ruta, datos):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=2, allow_nan=False) + '\n',
                    encoding='utf-8', newline='\n')


def filas_csv(ruta):
    with ruta.open(encoding='utf-8-sig', newline='') as archivo:
        return list(csv.DictReader(archivo))


def preparar_pronostico(oro):
    resumen = leer_json(oro / 'resumen.json')
    ruta_bronce = Path(resumen['captura_bronce'])
    manifiesto = leer_json(ruta_bronce / 'manifiesto.json')
    crudo = ruta_bronce / manifiesto['archivo']
    if hashlib.sha256(crudo.read_bytes()).hexdigest() != manifiesto['sha256']:
        raise ValueError('El SHA-256 del Bronce del pronóstico no coincide')
    historico = [
        {'fecha': fila['fecha'][:7], 'salud': float(fila['salud'])}
        for fila in filas_csv(oro / 'serie_ipc_salud.csv')
    ]
    modelo = resumen['modelo_publicado']
    pronostico = resumen['pronostico']
    if modelo:
        csv_pronostico = [
            {k: v if k == 'fecha' else float(v) for k, v in fila.items()}
            for fila in filas_csv(oro / 'pronostico_publicado.csv')
        ]
        if pronostico != csv_pronostico:
            raise ValueError('El resumen y el CSV del pronóstico difieren')
    periodo = resumen['caracterizacion']
    if (len(historico), historico[0]['fecha'], historico[-1]['fecha']) != (
            periodo['periodos'], periodo['inicio'], periodo['fin']):
        raise ValueError('La serie y el resumen del pronóstico difieren')
    return {
        'fuente': manifiesto['fuente'],
        'url': manifiesto['url'],
        'consultado_utc': manifiesto['consultado_utc'],
        'sha256_bronce': manifiesto['sha256'],
        'bronce': crudo.as_posix(),
        'base_indice': manifiesto['series']['CP06'],
        'serie': historico,
        'modelo': modelo,
        'menor_error_prueba': resumen['menor_error_prueba'],
        'periodo_prueba': resumen['prueba'],
        'metricas_prueba': next((fila for fila in resumen['comparacion'] if fila['modelo'] == modelo), None),
        'metricas_origenes': next(
            (fila for fila in resumen['validacion_origenes_promedio'] if fila['modelo'] == modelo), None),
        'pronostico': pronostico or [],
    }


def preparar_mapa(oro, manifiesto):
    meta = leer_json(manifiesto)
    crudo = manifiesto.parent / meta['archivo']
    raw = crudo.read_bytes()
    if hashlib.sha256(raw).hexdigest() != meta['sha256']:
        raise ValueError('El SHA-256 del Bronce de OSM no coincide')
    elementos = json.loads(raw)['elements']
    vias = {f"way/{e['id']}" for e in elementos if e['type'] == 'way'}
    nodos = {f"node/{e['id']}" for e in elementos if e['type'] == 'node'}
    oro_osm = filas_csv(oro / 'oro_dentistas_osm.csv')
    if {fila['registro_origen'] for fila in oro_osm} != nodos or len(oro_osm) != len(nodos):
        raise ValueError('Las filas de Oro no corresponden a los nodos de Bronce')
    publicados = []
    for fila in oro_osm:
        cercanas = fila['vias_osm_mas_cercanas'].split('|') if fila['vias_osm_mas_cercanas'] else []
        if (fila['sha256'] != meta['sha256'] or fila['fecha_utc'] != meta['consultado_utc']
                or fila['archivo_bronce'] != crudo.as_posix() or not set(cercanas) <= vias):
            raise ValueError('El linaje de Oro no coincide con Bronce OSM')
        publicados.append({
            'nodo': fila['registro_origen'], 'vias': cercanas,
            'distancia_m': float(fila['distancia_via_m']) if cercanas else None,
        })
    return {
        'consultado_utc': meta['consultado_utc'],
        'sha256_bronce': meta['sha256'],
        'bronce': crudo.as_posix(),
        'total_vias': len(vias),
        'filas': publicados,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--oro-pronostico', type=Path, required=True)
    parser.add_argument('--oro-osm', type=Path, required=True)
    parser.add_argument('--manifiesto-osm', type=Path, required=True)
    args = parser.parse_args()
    pronostico = preparar_pronostico(args.oro_pronostico)
    mapa = preparar_mapa(args.oro_osm, args.manifiesto_osm)
    escribir_json(OBSERVATORIO / 'pronostico.json', pronostico)
    escribir_json(OBSERVATORIO / 'mapa-osm.json', mapa)
    PUBLICO.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(args.oro_osm / 'mapa_dentistas_osm.png', PUBLICO / 'mapa-dentistas.png')


if __name__ == '__main__':
    main()
