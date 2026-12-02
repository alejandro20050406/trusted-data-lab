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
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
ANALISIS = ['docs/E3/analisis-multivariado.md', 'consultorio/lib/observatorio/mapa-pca.json']
# Rutas de la carpeta temporal en cualquiera de sus formas (larga, corta 8.3, con / o \).
RUTA_TEMPORAL = re.compile(r'(?:[A-Za-z]:|/[a-z]|/tmp)[\\/][^\s"\']*?tdl-repro-[A-Za-z0-9_]+')
# También rutas con barras escapadas (C:\\Users\\...) y de Git Bash (/c/Users/...).
RUTA_USUARIO = re.compile(r'(?:[A-Za-z]:|/[a-z])[\\/]+Users[\\/]+[^\\/\s"\']+', re.IGNORECASE)


def limpiar(texto):
    """Sustituye rutas temporales y de usuario para no guardar datos personales."""
    return RUTA_USUARIO.sub('<usuario>', RUTA_TEMPORAL.sub('<temporal>', texto))


def _sha(ruta):
    return hashlib.sha256(Path(ruta).read_bytes()).hexdigest()


def _correr(pasos, comando, cwd, python=None):
    inicio = time.monotonic()
    proceso = subprocess.run(comando, cwd=cwd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    pasos.append({
        'comando': limpiar(' '.join(['python' if python and c == python else c for c in map(str, comando)])),
        'codigo_salida': proceso.returncode,
        'segundos': round(time.monotonic() - inicio, 1),
        'ultimas_lineas': [limpiar(linea) for linea in (proceso.stdout + proceso.stderr).strip().splitlines()[-3:]],
    })
    if proceso.returncode != 0:
        raise RuntimeError(f'falló: {pasos[-1]["comando"]}')
    return proceso.stdout


def _sin_marca_de_tiempo(nombre, ruta):
    """Contenido comparable de los dos archivos que llevan la fecha de publicación.

    `datapackage.json` guarda en `created` el momento en que se publicó; `SHA256SUMS.txt`
    incluye la huella de ese archivo. Se comparan sin ese campo y sin esa línea.
    """
    if nombre == 'datapackage.json':
        datos = json.loads(Path(ruta).read_text(encoding='utf-8'))
        datos.pop('created', None)
        return json.dumps(datos, sort_keys=True)
    if nombre == 'SHA256SUMS.txt':
        lineas = Path(ruta).read_text(encoding='utf-8').splitlines()
        return '\n'.join(linea for linea in lineas if 'datapackage.json' not in linea)
    return None


def comparar(original, reproducido, nombres):
    filas = []
    for nombre in nombres:
        a, b = Path(original) / nombre, Path(reproducido) / nombre
        fila = {'archivo': nombre, 'sha256_versionado': _sha(a) if a.exists() else None,
                'sha256_reproducido': _sha(b) if b.exists() else None}
        fila['igual'] = fila['sha256_versionado'] is not None and fila['sha256_versionado'] == fila['sha256_reproducido']
        if not fila['igual'] and a.exists() and b.exists() and _sin_marca_de_tiempo(Path(nombre).name, a) is not None:
            fila['igual_sin_fecha_de_publicacion'] = (
                _sin_marca_de_tiempo(Path(nombre).name, a) == _sin_marca_de_tiempo(Path(nombre).name, b))
        filas.append(fila)
    return filas


def verificar(ref_bronce=None):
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
        if ref_bronce:
            corte = _correr(pasos, ['git', 'rev-parse', '--verify', '--end-of-options',
                                   f'{ref_bronce}^{{commit}}'], clon).strip()
            resultado['commit_bronce'] = corte
            _correr(pasos, ['git', 'restore', f'--source={corte}', '--worktree', '--',
                            'datos/bronce/odontologia', 'datos/bronce/imd_catalogo'], clon)
        _correr(pasos, [sys.executable, '-m', 'venv', str(temporal / 'venv')], temporal)
        pasos[-1]['comando'] = 'python -m venv <temporal>/venv'
        py = str(temporal / 'venv' / ('Scripts' if sys.platform == 'win32' else 'bin') / 'python')
        _correr(pasos, [py, '-m', 'pip', 'install', '--quiet', '-r', 'requirements-e3.txt'], clon, py)
        _correr(pasos, [py, '-m', 'src.e1', '--salida', str(temporal / 'salida-e1')], clon, py)
        _correr(pasos, [py, '-m', 'scripts.publicar_dataset_e3', '--desde', str(temporal / 'salida-e1'),
                        '--destino', str(temporal / 'dataset')], clon, py)
        for paso in pasos[-2:]:
            paso['comando'] = paso['comando'].replace(str(temporal), '<temporal>')
        # Se compara contra lo versionado en el commit clonado, no contra el árbol de trabajo local.
        publicado = clon / 'datos' / 'publicado' / 'e3'
        resultado['dataset'] = comparar(publicado, temporal / 'dataset',
                                        sorted(p.name for p in publicado.iterdir() if p.is_file()))
        rastreados = subprocess.run(['git', 'ls-files', 'docs/E3/multivariado', *ANALISIS], cwd=clon,
                                    capture_output=True, text=True, check=True).stdout.split()
        versionado = temporal / 'versionado'
        for nombre in rastreados:
            (versionado / nombre).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(clon / nombre, versionado / nombre)
        # El análisis se corre sobre el dataset versionado del clon, como lo haría un tercero.
        _correr(pasos, [py, '-m', 'scripts.analisis_multivariado_e3'], clon, py)
        resultado['analisis'] = comparar(versionado, clon, sorted(rastreados))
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
    resultado['diferentes_solo_por_fecha_de_publicacion'] = [
        f['archivo'] for f in todos if not f['igual'] and f.get('igual_sin_fecha_de_publicacion')]
    resultado['diferencias_reales'] = [f for f in resultado['diferentes']
                                       if f not in resultado['diferentes_solo_por_fecha_de_publicacion']]
    return resultado


def principal(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--salida', type=Path)
    parser.add_argument('--bronce-ref', metavar='COMMIT',
                        help='usa las capturas comerciales de ese commit en el clon temporal')
    args = parser.parse_args(argv)
    r = verificar(args.bronce_ref)
    if args.salida:
        args.salida.parent.mkdir(parents=True, exist_ok=True)
        args.salida.write_text(json.dumps(r, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(f"completado: {r['completado']}; iguales {r['archivos_iguales']} de {r['archivos_comparados']}; "
          f"diferentes: {r['diferentes']}; reales: {r['diferencias_reales']}")
    return 0 if r['completado'] and not r['diferencias_reales'] else 1


if __name__ == '__main__':
    sys.exit(principal())
