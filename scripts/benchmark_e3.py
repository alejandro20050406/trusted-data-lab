"""Comparativa medida del pipeline Bronce -> Plata -> Oro antes y después de E3.

Crea un `git worktree` temporal con la versión anterior (por defecto el commit
e74c2da, punto de partida de E3) y ejecuta ambas versiones sobre los mismos archivos
Bronce, en procesos separados y alternados. Por cada corrida registra:

- tiempo de `ejecutar()` (segundos, reloj de pared con `perf_counter`);
- memoria máxima del proceso (pico del conjunto de trabajo en Windows, RSS máximo en Linux);
- opcionalmente (`--tracemalloc`), el pico de memoria asignada por Python en una corrida
  adicional, porque el rastreo agrega costo de tiempo;
- errores: fallas de ejecución y violaciones del contrato Oro sobre la salida.

También compara archivo por archivo las salidas de ambas versiones para comprobar que
la optimización no cambió los resultados.

Uso:
    python -m scripts.benchmark_e3 --repeticiones 3 --salida docs/E3/benchmark
"""
import argparse
import csv
import datetime as dt
import hashlib
import json
import platform
import shutil
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
ANTES = 'e74c2da'

CORREDOR = r'''
import json, sys, threading, time, tracemalloc
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
import psutil
from src.e1 import ejecutar
args = json.loads(sys.argv[1])
proceso = psutil.Process()
pico = [proceso.memory_info().rss]
alto = threading.Event()
def muestrear():
    while not alto.is_set():
        pico[0] = max(pico[0], proceso.memory_info().rss)
        time.sleep(0.02)
hilo = threading.Thread(target=muestrear, daemon=True); hilo.start()
if args['traza']:
    tracemalloc.start()
inicio = time.perf_counter(); error = None; resumen = None
try:
    resumen = ejecutar(Path(args['bronce']), Path(args['salida']), Path(args['catalogo']),
                       Path(args['referencias']), Path(args['imd']))
except Exception as exc:
    error = f'{type(exc).__name__}: {exc}'
segundos = time.perf_counter() - inicio
traza = tracemalloc.get_traced_memory()[1] if args['traza'] else None
alto.set(); hilo.join()
info = proceso.memory_info()
pico_proceso = getattr(info, 'peak_wset', None) or max(pico[0], info.rss)
print('@@RESULTADO@@' + json.dumps({'segundos': segundos, 'memoria_pico_bytes': pico_proceso,
      'tracemalloc_pico_bytes': traza, 'error': error,
      'resumen': {k: v for k, v in (resumen or {}).items() if k != 'capturas_imdent'}}))
'''


def correr(arbol, entradas, salida, traza=False):
    args = dict(entradas, salida=str(salida), traza=traza)
    proc = subprocess.run([sys.executable, '-c', CORREDOR, json.dumps(args)], cwd=arbol,
                          capture_output=True, text=True, encoding='utf-8')
    for linea in proc.stdout.splitlines():
        if linea.startswith('@@RESULTADO@@'):
            return json.loads(linea[len('@@RESULTADO@@'):])
    return {'segundos': None, 'memoria_pico_bytes': None, 'tracemalloc_pico_bytes': None,
            'error': f'proceso terminó con código {proc.returncode}: {proc.stderr[-500:]}', 'resumen': {}}


def huella(ruta):
    return hashlib.sha256(ruta.read_bytes()).hexdigest()


def comparar_salidas(a, b):
    nombres = sorted({p.name for p in a.iterdir()} | {p.name for p in b.iterdir()})
    filas = []
    for nombre in nombres:
        pa, pb = a / nombre, b / nombre
        ha = huella(pa) if pa.exists() else ''
        hb = huella(pb) if pb.exists() else ''
        identico, nota = bool(ha) and ha == hb, ''
        if not identico and ha and hb and nombre.endswith('.json'):
            ja = json.loads(pa.read_text(encoding='utf-8'))
            jb = json.loads(pb.read_text(encoding='utf-8'))
            if isinstance(ja, dict) and isinstance(jb, dict):
                # Solo se toleran claves nuevas de la versión posterior; las existentes deben coincidir.
                nuevas = sorted(set(jb) - set(ja))
                identico = ja == {k: v for k, v in jb.items() if k in ja}
                nota = 'claves nuevas: ' + ', '.join(nuevas) if identico and nuevas else ''
        filas.append({'archivo': nombre, 'sha256_antes': ha, 'sha256_despues': hb,
                      'identico': identico, 'nota': nota})
    return filas


def contar_violaciones(salida):
    from src.contrato_oro import revisar_oro
    ruta = salida / 'oro_inventario.csv'
    if not ruta.exists():
        return None
    with ruta.open(encoding='utf-8-sig', newline='') as archivo:
        return len(revisar_oro(list(csv.DictReader(archivo))))


ESCENARIOS = {
    'control_sin_fallas': 'Copia sin alterar (referencia).',
    'html_imdent_alterado': 'Se modifica un byte de una página Imdent (SHA-256 distinto).',
    'html_imdent_faltante': 'Se borra una página Imdent listada en el manifiesto.',
    'manifiesto_dental_corrupto': 'JSON del manifiesto dental truncado.',
    'manifiesto_dental_no_lista': 'El manifiesto dental es un objeto y no una lista.',
    'manifiesto_imdent_corrupto': 'JSON del manifiesto Imdent truncado.',
    'manifiesto_imdent_version': 'El manifiesto Imdent declara una versión desconocida.',
    'catalogo_issste_hash': 'El SHA-256 del manifiesto ISSSTE no coincide con el archivo.',
    'referencias_esquema': 'El CSV de correspondencias tiene columnas inesperadas.',
}


def preparar_escenario(nombre, origen, destino):
    """Copia una muestra pequeña de Bronce real y le inyecta una falla."""
    shutil.copytree(origen, destino)
    dental = next(destino.glob('odontologia/*/manifiesto.json'))
    imd = next(destino.glob('imd/*/manifiesto.json'))
    issste = next(destino.glob('issste/*/manifiesto.json'))
    if nombre == 'html_imdent_alterado':
        pagina = sorted(imd.parent.glob('*.html'))[0]
        datos = bytearray(pagina.read_bytes()); datos[-2] ^= 1; pagina.write_bytes(bytes(datos))
    elif nombre == 'html_imdent_faltante':
        sorted(imd.parent.glob('*.html'))[0].unlink()
    elif nombre == 'manifiesto_dental_corrupto':
        dental.write_text(dental.read_text(encoding='utf-8-sig')[:-10], encoding='utf-8')
    elif nombre == 'manifiesto_dental_no_lista':
        dental.write_text('{"estado": "ok"}', encoding='utf-8')
    elif nombre == 'manifiesto_imdent_corrupto':
        imd.write_text(imd.read_text(encoding='utf-8-sig')[:-10], encoding='utf-8')
    elif nombre == 'manifiesto_imdent_version':
        meta = json.loads(imd.read_text(encoding='utf-8-sig')); meta['version'] = 99
        imd.write_text(json.dumps(meta), encoding='utf-8')
    elif nombre == 'catalogo_issste_hash':
        meta = json.loads(issste.read_text(encoding='utf-8-sig')); meta['sha256'] = '0' * 64
        issste.write_text(json.dumps(meta), encoding='utf-8')
    elif nombre == 'referencias_esquema':
        (destino / 'referencias.csv').write_text('fuente,url\nx,https://x.test\n', encoding='utf-8')
    return {'bronce': str(destino / 'odontologia'), 'imd': str(destino / 'imd'),
            'catalogo': str(issste), 'referencias': str(destino / 'referencias.csv')}


def inyeccion_fallas(arboles, entradas, temporal):
    muestra = temporal / 'muestra'
    (muestra / 'odontologia').mkdir(parents=True)
    dental = sorted(Path(entradas['bronce']).glob('*/manifiesto.json'))[-1].parent
    shutil.copytree(dental, muestra / 'odontologia' / dental.name)
    # La captura Imdent completa (estado "completa") con menos páginas, para que la muestra sea rápida.
    completas = [m.parent for m in Path(entradas['imd']).glob('*/manifiesto.json')
                 if json.loads(m.read_text(encoding='utf-8-sig')).get('estado') == 'completa']
    imd = min(completas, key=lambda d: (sum(1 for _ in d.glob('*.html')), d.name))
    shutil.copytree(imd, muestra / 'imd' / imd.name)
    catalogo = Path(entradas['catalogo']).parent
    shutil.copytree(catalogo, muestra / 'issste' / catalogo.name)
    shutil.copy(entradas['referencias'], muestra / 'referencias.csv')
    filas = []
    for nombre, descripcion in ESCENARIOS.items():
        datos = preparar_escenario(nombre, muestra, temporal / f'escenario-{nombre}')
        for version, arbol in arboles.items():
            destino = temporal / f'escenario-{nombre}-{version}'
            resultado = correr(arbol, datos, destino)
            resumen = resultado['resumen']
            filas.append({'escenario': nombre, 'descripcion': descripcion, 'version': version,
                          'corrida_abortada': bool(resultado['error']),
                          'error': (resultado['error'] or '').replace(str(temporal), '<temporal>')[:200],
                          'oro_generado': (destino / 'oro_inventario.csv').exists(),
                          'oro_filas': resumen.get('oro_filas'),
                          'cuarentena': resumen.get('cuarentena'),
                          'errores_entrada_registrados': len(resumen.get('errores_entrada', []))})
            print('falla', nombre, version, bool(resultado['error']), flush=True)
    return filas


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--antes', default=ANTES, help='commit o tag de la versión anterior')
    parser.add_argument('--repeticiones', type=int, default=3)
    parser.add_argument('--tracemalloc', action='store_true',
                        help='agrega una corrida con tracemalloc por versión (lenta en la versión anterior)')
    parser.add_argument('--salida', type=Path, default=Path('docs/E3/benchmark'))
    parser.add_argument('--bronce', type=Path, default=Path('datos/bronce/odontologia'))
    parser.add_argument('--imd-bronce', type=Path, default=Path('datos/bronce/imd_catalogo'))
    parser.add_argument('--catalogo', type=Path,
                        default=Path('datos/bronce/issste_insumos/20261113T015745409442Z/manifiesto.json'))
    parser.add_argument('--referencias', type=Path, default=Path('datos/referencias/correspondencias_issste.csv'))
    args = parser.parse_args()
    if args.repeticiones < 1:
        parser.error('--repeticiones debe ser al menos 1')
    entradas = {'bronce': str(args.bronce.resolve()), 'imd': str(args.imd_bronce.resolve()),
                'catalogo': str(args.catalogo.resolve()), 'referencias': str(args.referencias.resolve())}
    commit_antes = subprocess.run(['git', 'rev-parse', args.antes], cwd=RAIZ, capture_output=True,
                                  text=True, check=True).stdout.strip()
    commit_despues = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=RAIZ, capture_output=True,
                                    text=True, check=True).stdout.strip()
    temporal = Path(tempfile.mkdtemp(prefix='bench-e3-'))
    arbol_antes = temporal / 'antes'
    subprocess.run(['git', 'worktree', 'add', '--detach', str(arbol_antes), commit_antes], cwd=RAIZ,
                   check=True, capture_output=True)
    arboles = {'antes': arbol_antes, 'despues': RAIZ}
    corridas = []
    try:
        for repeticion in range(1, args.repeticiones + 1):
            for version, arbol in arboles.items():
                destino = temporal / f'{version}-{repeticion}'
                resultado = correr(arbol, entradas, destino)
                corridas.append({'version': version, 'repeticion': repeticion, 'medicion': 'tiempo_y_memoria',
                                 **{k: resultado[k] for k in ('segundos', 'memoria_pico_bytes', 'error')},
                                 'violaciones_contrato_oro': contar_violaciones(destino),
                                 'validos': resultado['resumen'].get('validos'),
                                 'cuarentena': resultado['resumen'].get('cuarentena'),
                                 'oro_filas': resultado['resumen'].get('oro_filas')})
                print(version, repeticion, resultado['segundos'], resultado['error'], flush=True)
        trazas = {}
        for version, arbol in (arboles.items() if args.tracemalloc else ()):
            resultado = correr(arbol, entradas, temporal / f'{version}-traza', traza=True)
            trazas[version] = resultado['tracemalloc_pico_bytes']
        # Si alguna versión falló antes de crear su salida no hay nada que comparar; se
        # informa como no idéntico en lugar de perder las mediciones ya hechas.
        if (temporal / 'antes-1').is_dir() and (temporal / 'despues-1').is_dir():
            equivalencia = comparar_salidas(temporal / 'antes-1', temporal / 'despues-1')
        else:
            equivalencia = [{'archivo': '(sin salida)', 'sha256_antes': '', 'sha256_despues': '',
                             'identico': False, 'nota': 'una versión no generó salida'}]
        fallas = inyeccion_fallas(arboles, entradas, temporal)
    finally:
        subprocess.run(['git', 'worktree', 'remove', '--force', str(arbol_antes)], cwd=RAIZ, capture_output=True)
        shutil.rmtree(temporal, ignore_errors=True)

    def resumen_version(version):
        filas = [c for c in corridas if c['version'] == version]
        tiempos = [c['segundos'] for c in filas if c['segundos'] is not None]
        memorias = [c['memoria_pico_bytes'] for c in filas if c['memoria_pico_bytes'] is not None]
        return {'corridas': len(filas), 'fallas_ejecucion': sum(bool(c['error']) for c in filas),
                'segundos_mediana': statistics.median(tiempos) if tiempos else None,
                'segundos_min': min(tiempos) if tiempos else None,
                'segundos_max': max(tiempos) if tiempos else None,
                'memoria_pico_mb_mediana': statistics.median(memorias) / 2**20 if memorias else None,
                'tracemalloc_pico_mb': trazas[version] / 2**20 if trazas.get(version) else None,
                'violaciones_contrato_oro': filas[0]['violaciones_contrato_oro'] if filas else None}

    antes, despues = resumen_version('antes'), resumen_version('despues')

    def cambio(clave):
        if antes[clave] in (None, 0) or despues[clave] is None:
            return None
        return 100.0 * (despues[clave] - antes[clave]) / antes[clave]

    resultado = {
        'fecha_utc': dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds'),
        'equipo': {'sistema': platform.platform(), 'python': platform.python_version(),
                   'procesador': platform.processor()},
        'commit_antes': commit_antes, 'commit_despues': commit_despues,
        'repeticiones': args.repeticiones, 'antes': antes, 'despues': despues,
        'cambio_porcentual': {'tiempo': cambio('segundos_mediana'), 'memoria_pico': cambio('memoria_pico_mb_mediana'),
                              'tracemalloc_pico': cambio('tracemalloc_pico_mb')},
        'salidas_identicas': all(f['identico'] for f in equivalencia),
        'inyeccion_fallas': {v: {'escenarios': sum(f['version'] == v for f in fallas),
                                 'corridas_abortadas': sum(f['version'] == v and f['corrida_abortada'] for f in fallas),
                                 'sin_oro': sum(f['version'] == v and not f['oro_generado'] for f in fallas)}
                             for v in ('antes', 'despues')},
        'nota': 'Mismas entradas Bronce y mismo equipo; corridas alternadas antes/después.',
    }
    args.salida.mkdir(parents=True, exist_ok=True)
    (args.salida / 'resultados.json').write_text(json.dumps(resultado, ensure_ascii=False, indent=2), encoding='utf-8')
    with (args.salida / 'corridas.csv').open('w', encoding='utf-8', newline='') as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(corridas[0]))
        escritor.writeheader(); escritor.writerows(corridas)
    with (args.salida / 'equivalencia_salidas.csv').open('w', encoding='utf-8', newline='') as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=['archivo', 'sha256_antes', 'sha256_despues', 'identico', 'nota'])
        escritor.writeheader(); escritor.writerows(equivalencia)
    with (args.salida / 'inyeccion_fallas.csv').open('w', encoding='utf-8', newline='') as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(fallas[0]))
        escritor.writeheader(); escritor.writerows(fallas)
    print(json.dumps(resultado, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
