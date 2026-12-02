"""Registra el corte y las huellas del candidato del observatorio."""

import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path


def huella(ruta):
    with Path(ruta).open('rb') as archivo:
        return hashlib.file_digest(archivo, 'sha256').hexdigest()


def manifiesto(tablero, entrada):
    datos = json.loads(tablero.read_text(encoding='utf-8'))
    esperado = huella(entrada)
    if datos['sha256_entrada'] != esperado:
        raise ValueError('La huella del tablero no coincide con su entrada Oro')
    return {
        'estado': 'candidato',
        'fecha_generacion_utc': dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds'),
        'corte_utc': datos['fecha_corte_datos'],
        'unidades': datos['n_unidades'],
        'sha_codigo': os.environ.get('GITHUB_SHA_CANDIDATO', os.environ.get('GITHUB_SHA')),
        'captura_id': os.environ.get('CAPTURA_ID') or None,
        'captura_intento': os.environ.get('CAPTURA_INTENTO') or None,
        'puerta_consumo_json': 'aprobada',
        'sha256_oro': esperado,
        'sha256_tablero': huella(tablero),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tablero', type=Path)
    parser.add_argument('entrada', type=Path)
    args = parser.parse_args()
    destino = args.tablero.with_name('manifiesto.json')
    destino.write_text(json.dumps(manifiesto(args.tablero, args.entrada), indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
