"""Reproducibilidad: un tercero clona el repositorio y obtiene los mismos resultados.

Clona el commit actual (HEAD) en una carpeta temporal limpia, crea un entorno virtual nuevo,
instala `requirements-e3.txt`, corre el flujo documentado y compara las huellas SHA-256 de
las salidas con las versionadas:

1. `python -m src.e1` y `python -m scripts.publicar_dataset_e3` contra `datos/publicado/e3/`.
2. `python -m scripts.analisis_multivariado_e3` contra `docs/E3/multivariado/`, el documento
   de análisis y el JSON del tablero.

Uso:
    python -m scripts.verificar_reproducibilidad --salida docs/E3/calidad/evidencia/reproducibilidad.json

Requiere red para instalar dependencias. Las rutas temporales se registran como `<temporal>`.
"""
import argparse
import datetime as dt
import hashlib
import json
import platform
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
ANALISIS = ['docs/E3/analisis-multivariado.md', 'consultorio/lib/observatorio/mapa-pca.json']


def _sha(ruta):
    return hashlib.sha256(Path(ruta).read_bytes()).hexdigest()


def _correr(pasos, comando, cwd, python=None):
    inicio = time.monotonic()
    proceso = subprocess.run(comando, cwd=cwd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    pasos.append({
        'comando': ' '.join(['python' if python and c == python else c for c in map(str, comando)]),
        'codigo_salida': proceso.returncode,
        'segundos': round(time.monotonic() - inicio, 1),
        'ultimas_lineas': [linea.replace(str(cwd), '<temporal>') for linea in
                           (proceso.stdout + proceso.stderr).strip().splitlines()[-3:]],
    })
    if proceso.returncode != 0:
        raise RuntimeError(f'falló: {pasos[-1]["comando"]}')


def comparar(original, reproducido, nombres):
    filas = []
    for nombre in nombres:
        a, b = Path(original) / nombre, Path(reproducido) / nombre
        filas.append({'archivo': nombre, 'sha256_versionado': _sha(a) if a.exists() else None,
                      'sha256_reproducido': _sha(b) if b.exists() else None})
        filas[-1]['igual'] = filas[-1]['sha256_versionado'] == filas[-1]['sha256_reproducido']
    return filas


def verificar():
    commit = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=RAIZ, capture_output=True, text=True,
                            check=True).stdout.strip()
    sucio = subprocess.run(['git', 'status', '--porcelain', '--untracked-files=no'], cwd=RAIZ,
                           capture_output=True, text=True, check=True).stdout.strip()
    pasos = []
    resultado = {'commit': commit, 'arbol_local_con_cambios_sin_commit': bool(sucio),
                 'fecha_utc': dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds'),
                 'python_anfitrion': platform.python_version(), 'sistema': platform.platform(terse=True),
                 'pasos': pasos}
    temporal = Path(tempfile.mkdtemp(prefix='tdl-repro-'))
    try:
        clon = temporal / 'repo'
        _correr(pasos, ['git', 'clone', '--quiet', '--no-hardlinks', str(RAIZ), str(clon)], temporal)
        pasos[-1]['comando'] = 'git clone <repositorio local> <temporal>/repo'
        _correr(pasos, ['git', 'checkout', '--quiet', commit], clon)
        _correr(pasos, [sys.executable, '-m', 'venv', str(temporal / 'venv')], temporal)
        pasos[-1]['comando'] = 'python -m venv <temporal>/venv'
        py = str(temporal / 'venv' / ('Scripts' if sys.platform == 'win32' else 'bin') / 'python')
        _correr(pasos, [py, '-m', 'pip', 'install', '--quiet', '-r', 'requirements-e3.txt'], clon, py)
        _correr(pasos, [py, '-m', 'src.e1', '--salida', str(temporal / 'salida-e1')], clon, py)
        _correr(pasos, [py, '-m', 'scripts.publicar_dataset_e3', '--desde', str(temporal / 'salida-e1'),
                        '--destino', str(temporal / 'dataset')], clon, py)
        for paso in pasos[-2:]:
            paso['comando'] = paso['comando'].replace(str(temporal), '<temporal>')
        publicado = RAIZ / 'datos' / 'publicado' / 'e3'
        resultado['dataset'] = comparar(publicado, temporal / 'dataset',
                                        sorted(p.name for p in publicado.iterdir() if p.is_file()))
        # El análisis se corre sobre el dataset versionado del clon, como lo haría un tercero.
        _correr(pasos, [py, '-m', 'scripts.analisis_multivariado_e3'], clon, py)
        multivariado = sorted(f'docs/E3/multivariado/{p.name}' for p in (RAIZ / 'docs/E3/multivariado').iterdir())
        resultado['analisis'] = comparar(RAIZ, clon, multivariado + ANALISIS)
        _correr(pasos, [py, '-m', 'unittest', 'discover', '-s', 'tests'], clon, py)
        resultado['completado'] = True
    except RuntimeError as error:
        resultado['completado'] = False
        resultado['error'] = str(error).replace(str(temporal), '<temporal>')
    finally:
        shutil.rmtree(temporal, ignore_errors=True)
    todos = resultado.get('dataset', []) + resultado.get('analisis', [])
    resultado['archivos_comparados'] = len(todos)
    resultado['archivos_iguales'] = sum(f['igual'] for f in todos)
    resultado['diferentes'] = [f['archivo'] for f in todos if not f['igual']]
    return resultado


def principal(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--salida', type=Path)
    args = parser.parse_args(argv)
    r = verificar()
    if args.salida:
        args.salida.parent.mkdir(parents=True, exist_ok=True)
        args.salida.write_text(json.dumps(r, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f"completado: {r['completado']}; iguales {r['archivos_iguales']} de {r['archivos_comparados']}; "
          f"diferentes: {r['diferentes']}")
    return 0 if r['completado'] and not r['diferentes'] else 1


if __name__ == '__main__':
    sys.exit(principal())
