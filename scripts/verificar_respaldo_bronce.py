"""Restaura Bronce de una referencia Git en memoria y comprueba sus manifiestos."""

import argparse
from collections import defaultdict
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import subprocess
import tarfile


def verificar(ref):
    sha = subprocess.check_output(
        ['git', 'rev-parse', '--verify', '--end-of-options', f'{ref}^{{commit}}'], text=True
    ).strip()
    datos = subprocess.check_output(['git', 'archive', '--format=tar', sha, 'datos/bronce'])
    resultado = defaultdict(lambda: {'correctas': 0, 'sin_coincidencia': 0, 'omitidas': 0, 'sin_manifiesto': 0})
    with tarfile.open(fileobj=io.BytesIO(datos), mode='r:') as respaldo:
        restaurados = {m.name: m for m in respaldo if m.isfile()}
        documentados = set()
        for nombre, miembro in restaurados.items():
            ruta = PurePosixPath(nombre)
            if ruta.name != 'manifiesto.json':
                continue
            manifest = json.load(respaldo.extractfile(miembro))
            entradas = manifest if isinstance(manifest, list) else manifest.get('paginas', [manifest])
            for entrada in entradas:
                fuente = resultado[ruta.parts[2]]
                if not entrada.get('archivo') or not entrada.get('sha256'):
                    fuente['omitidas'] += 1
                    continue
                archivo = str(ruta.with_name(entrada['archivo']))
                documentados.add(archivo)
                esperado = entrada['sha256']
                if archivo in restaurados:
                    with respaldo.extractfile(restaurados[archivo]) as contenido:
                        coincide = hashlib.file_digest(contenido, 'sha256').hexdigest() == esperado
                else:
                    coincide = False
                fuente['correctas' if coincide else 'sin_coincidencia'] += 1
        for nombre in restaurados.keys() - documentados:
            ruta = PurePosixPath(nombre)
            if ruta.name != 'manifiesto.json':
                resultado[ruta.parts[2]]['sin_manifiesto'] += 1
    return {'sha_base': sha, 'fuentes': dict(sorted(resultado.items()))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ref')
    parser.add_argument('--salida', type=Path)
    args = parser.parse_args()
    resultado = verificar(args.ref)
    texto = json.dumps(resultado, indent=2) + '\n'
    if args.salida:
        args.salida.write_text(texto, encoding='utf-8')
    print(texto, end='')
    return int(any(datos['sin_coincidencia'] for datos in resultado['fuentes'].values()))


if __name__ == '__main__':
    raise SystemExit(main())
