"""Mide los criterios del Sello TDL y genera `docs/E3/sello-tdl.md`.

Mide aquí la disponibilidad de la captura (API de GitHub mediante `gh`) y la completitud de
la capa Oro. Las otras mediciones las producen sus propios comandos y este script solo las
lee de `docs/E3/calidad/evidencia/`:

- cobertura: `coverage run --branch --source=src,scripts -m unittest discover -s tests`
  y `coverage json -o docs/E3/calidad/evidencia/cobertura.json`;
- secretos: `python -m scripts.escanear_secretos --salida docs/E3/calidad/evidencia/secretos.json`;
- reproducibilidad: `python -m scripts.verificar_reproducibilidad --salida docs/E3/calidad/evidencia/reproducibilidad.json`;
- auditoría: `docs/E3/calidad/cierre-auditoria.md` (sin reporte recibido, ver ese documento).

Uso:
    python -m scripts.medir_sello_tdl            # consulta GitHub y regenera todo
    python -m scripts.medir_sello_tdl --sin-red  # reutiliza ejecuciones_captura.json guardado
"""
import argparse
import csv
import datetime as dt
import json
import re
import subprocess
from pathlib import Path
from zoneinfo import ZoneInfo

from src.contrato_oro import OBLIGATORIOS

RAIZ = Path(__file__).resolve().parents[1]
EVIDENCIA = RAIZ / 'docs' / 'E3' / 'calidad' / 'evidencia'
DOCUMENTO = RAIZ / 'docs' / 'E3' / 'sello-tdl.md'
ORO = RAIZ / 'datos' / 'publicado' / 'e3' / 'oro_inventario.csv'
WORKFLOW = 'captura-bronce.yml'
# Hora del cron en captura-bronce.yml ('23 12 * * *', UTC). GitHub puede retrasar el inicio
# varias horas; cada ejecución se asigna al día de su hora programada restando esta hora.
CRON_UTC = dt.timedelta(hours=12, minutes=23)
DIAS = 14


def _gh_json(*args):
    salida = subprocess.run(['gh', *args], cwd=RAIZ, capture_output=True, text=True, check=True).stdout
    return json.loads(salida)


def obtener_ejecuciones():
    repo = _gh_json('repo', 'view', '--json', 'nameWithOwner')['nameWithOwner']
    datos = _gh_json('api', f'repos/{repo}/actions/workflows/{WORKFLOW}/runs?per_page=100')
    campos = ('id', 'event', 'status', 'conclusion', 'created_at', 'run_started_at', 'head_branch', 'html_url')
    consultado = dt.datetime.now(dt.timezone.utc)
    return {'repositorio': repo, 'consultado_utc': consultado.isoformat(timespec='seconds'),
            'fecha_consulta': consultado.astimezone(ZoneInfo('America/Mexico_City')).date().isoformat(),
            'ejecuciones': [{c: e.get(c) for c in campos} for e in datos['workflow_runs']]}


def disponibilidad(registro, hoy=None):
    """Éxito de ejecuciones programadas en los 14 días completos anteriores a la consulta.

    Esperadas: una por día (el cron es diario). Un día cuenta como exitoso si al menos una
    ejecución programada asignada a ese día terminó en `success`. Un día sin ejecución cuenta
    como fallido. Se excluyen las ejecuciones manuales (workflow_dispatch).
    """
    if hoy is None:
        fecha_consulta = registro.get('fecha_consulta')
        hoy = (dt.date.fromisoformat(fecha_consulta) if fecha_consulta
               else dt.datetime.fromisoformat(registro['consultado_utc']).date())
    dias = [hoy - dt.timedelta(days=d) for d in range(DIAS, 0, -1)]
    por_dia = {d: [] for d in dias}
    for e in registro['ejecuciones']:
        if e['event'] != 'schedule':
            continue
        creada = dt.datetime.fromisoformat(e['created_at'].replace('Z', '+00:00'))
        dia = (creada - CRON_UTC).date()
        if dia in por_dia:
            por_dia[dia].append(e)
    detalle = []
    for d in dias:
        conclusiones = [e['conclusion'] for e in por_dia[d]]
        detalle.append({'dia_programado': d.isoformat(), 'ejecuciones': [e['id'] for e in por_dia[d]],
                        'conclusiones': conclusiones, 'exitoso': 'success' in conclusiones})
    exitosos = sum(f['exitoso'] for f in detalle)
    return {'desde': dias[0].isoformat(), 'hasta': dias[-1].isoformat(), 'esperadas': DIAS,
            'exitosas': exitosos, 'proporcion': exitosos / DIAS, 'detalle': detalle}


def campos_obligatorios(tipo):
    """Campos que el contrato Oro exige para cada tipo de fila."""
    campos = list(OBLIGATORIOS)
    if tipo == 'oferta_comercial':
        campos += ['precio_observado_mxn', 'url']
    else:  # catalogo_issste: la fuente no publica precio; por diseño no se exige.
        campos += ['clave_issste_verificada', 'unidad', 'nivel_atencion']
    return campos


def completitud(ruta=ORO):
    with open(ruta, encoding='utf-8-sig', newline='') as f:
        filas = list(csv.DictReader(f))
    por_columna, total, llenas, filas_completas = {}, 0, 0, 0
    for fila in filas:
        completa = True
        for campo in campos_obligatorios(fila['tipo_registro']):
            clave = (fila['tipo_registro'], campo)
            evaluadas, ok = por_columna.get(clave, (0, 0))
            lleno = bool(str(fila.get(campo) or '').strip())
            por_columna[clave] = (evaluadas + 1, ok + lleno)
            total += 1
            llenas += lleno
            completa &= lleno
        filas_completas += completa
    columnas = [{'tipo_registro': t, 'campo': c, 'evaluadas': n, 'no_vacias': ok, 'proporcion': ok / n}
                for (t, c), (n, ok) in sorted(por_columna.items())]
    return {'filas': len(filas), 'celdas_evaluadas': total, 'celdas_no_vacias': llenas,
            'proporcion_celdas': llenas / total, 'filas_completas': filas_completas,
            'proporcion_filas': filas_completas / len(filas), 'por_columna': columnas}


# Lo que puede cambiar después de medir sin invalidar la medición: la propia evidencia y el
# documento que la resume.
DESPUES_DE_MEDIR = re.compile(r'^(docs/E3/calidad/evidencia/|docs/E3/sello-tdl\.md$)')


def cambios_desde(commit):
    """Archivos que cambiaron entre `commit` y el árbol de trabajo, salvo la evidencia misma.

    Si la lista no está vacía, la medición hecha sobre `commit` ya no describe el estado actual.
    """
    salida = subprocess.run(['git', 'diff', '--name-only', commit], cwd=RAIZ, capture_output=True, text=True)
    if salida.returncode != 0:
        return [f'commit {commit[:7]} no encontrado']
    nuevos = subprocess.run(['git', 'ls-files', '--others', '--exclude-standard'], cwd=RAIZ,
                            capture_output=True, text=True).stdout.split()
    return sorted(p for p in set(salida.stdout.split() + nuevos)
                  if not DESPUES_DE_MEDIR.search(p) and not p.startswith('.claude/'))


def _leer(nombre):
    ruta = EVIDENCIA / nombre
    return json.loads(ruta.read_text(encoding='utf-8')) if ruta.exists() else None


def _pct(v):
    return f'{v * 100:.1f} %'


def escribir_documento(m):
    disp, comp, cob, sec, rep = m['disponibilidad'], m['completitud'], m['cobertura'], m['secretos'], m['reproducibilidad']
    filas = []
    veredictos = []

    def fila(criterio, umbral, medicion, comando, fecha, cumple):
        veredicto = 'Cumple' if cumple is True else ('No cumple' if cumple is False else 'No verificable')
        veredictos.append(veredicto)
        filas.append(f'| {criterio} | {umbral} | {medicion} | {comando} | {fecha} | **{veredicto}** |')

    fila('Disponibilidad medida de la captura', '95 % en los últimos 14 días',
         f"{disp['exitosas']} de {disp['esperadas']} días con ejecución programada exitosa = {_pct(disp['proporcion'])} "
         f"({disp['desde']} a {disp['hasta']})",
         '`python -m scripts.medir_sello_tdl` (API de Actions vía `gh api`)', m['fecha_disponibilidad'],
         disp['proporcion'] >= 0.95)
    fila('Completitud de la capa Oro (ISO/IEC 25012)', '95 %',
         f"{_pct(comp['proporcion_celdas'])} de celdas obligatorias no vacías ({comp['celdas_no_vacias']:,} de "
         f"{comp['celdas_evaluadas']:,}); {_pct(comp['proporcion_filas'])} de filas completas",
         '`python -m scripts.medir_sello_tdl`', m['fecha'], comp['proporcion_celdas'] >= 0.95)
    if cob:
        tot = cob['totals']
        fila('Cobertura de pruebas automáticas', '60 %',
             f"{tot['percent_covered']:.1f} % (líneas y ramas) de `src/` y `scripts/`; "
             f"{tot['covered_lines']:,} de {tot['num_statements']:,} líneas",
             '`coverage run --branch --source=src,scripts -m unittest discover -s tests`', cob['meta']['timestamp'][:10],
             tot['percent_covered'] >= 60)
    else:
        fila('Cobertura de pruebas automáticas', '60 %', 'sin medición', '—', '—', None)
    if sec:
        pendientes = m['cambios_sin_escanear']
        medicion = (f"{sec['secretos_expuestos']} en {sec['blobs_revisados']:,} blobs del historial completo hasta el "
                    f"commit `{sec['commit_escaneado'][:7]}`; "
                    f"{sec['hallazgos_por_clasificacion'].get('valor_de_prueba_declarado', 0)} valores de prueba declarados")
        if pendientes:
            medicion += '; desactualizado: cambiaron después ' + ', '.join(f'`{p}`' for p in pendientes[:5])
        fila('Secretos expuestos en el repositorio', '0', medicion, '`python -m scripts.escanear_secretos`',
             m['fecha_secretos'], None if pendientes else sec['secretos_expuestos'] == 0)
    else:
        fila('Secretos expuestos en el repositorio', '0', 'sin medición', '—', '—', None)
    fila('Hallazgos críticos de auditoría abiertos', '0',
         'No se recibió reporte de auditoría externa; no hay hallazgos que contar',
         '[cierre-auditoria.md](calidad/cierre-auditoria.md)', m['fecha'], None)
    if rep:
        reales = rep.get('diferencias_reales', rep['diferentes'])
        solo_fecha = rep.get('diferentes_solo_por_fecha_de_publicacion', [])
        ok = rep.get('completado') and not reales
        medicion = (f"Clon limpio del commit `{rep['commit'][:7]}`: {rep['archivos_iguales']} de "
                    f"{rep['archivos_comparados']} archivos con SHA-256 idéntico")
        if solo_fecha:
            medicion += ('; ' + ', '.join(f'`{d}`' for d in solo_fecha)
                         + ' solo difieren en la fecha de publicación (`created`)')
        if reales:
            medicion += '; con diferencias de contenido: ' + ', '.join(f'`{d}`' for d in reales)
        if not rep.get('completado'):
            medicion += f"; no terminó: {rep.get('error')}"
        pendientes = m['cambios_sin_reproducir']
        if pendientes:
            medicion += '; desactualizado: cambiaron después ' + ', '.join(f'`{p}`' for p in pendientes[:5])
        fila('Reproducibilidad', 'Un tercero clona y obtiene los mismos resultados', medicion,
             '`python -m scripts.verificar_reproducibilidad`', rep['fecha_utc'][:10], None if pendientes else bool(ok))
    else:
        fila('Reproducibilidad', 'Un tercero clona y obtiene los mismos resultados', 'sin medición', '—', '—', None)

    concedible = all(v == 'Cumple' for v in veredictos)
    detalle_disp = '\n'.join(
        f"| {d['dia_programado']} | {', '.join(str(i) for i in d['ejecuciones']) or '—'} | "
        f"{', '.join(c or 'en curso' for c in d['conclusiones']) or 'sin ejecución'} | {'sí' if d['exitoso'] else 'no'} |"
        for d in disp['detalle'])
    detalle_comp = '\n'.join(
        f"| {c['tipo_registro']} | `{c['campo']}` | {c['evaluadas']:,} | {c['no_vacias']:,} | {_pct(c['proporcion'])} |"
        for c in comp['por_columna'])
    no_cumplen = [f for f, v in zip(['disponibilidad', 'completitud', 'cobertura', 'secretos', 'auditoría',
                                     'reproducibilidad'], veredictos) if v != 'Cumple']
    texto = f"""# Solicitud del Sello TDL

> Generado por `python -m scripts.medir_sello_tdl` el {m['fecha']}. Las cifras salen de las mediciones guardadas en [`calidad/evidencia/`](calidad/evidencia/); no se editan a mano.

## Resultado

{'**Se solicita el sello: todos los criterios cumplen con evidencia.**' if concedible else '**No se solicita el sello como concedido.** No cumplen o no se pueden verificar: ' + ', '.join(no_cumplen) + '. La tabla da el valor real de cada criterio y la sección final, el plan para alcanzarlo.'}

| Criterio | Umbral | Medición real | Comando | Fecha | Veredicto |
| --- | --- | --- | --- | --- | --- |
{chr(10).join(filas)}

## Cómo se midió cada criterio

### Disponibilidad

Fuente: API de GitHub Actions para `.github/workflows/{WORKFLOW}`, consultada el {m['fecha_disponibilidad']} y guardada en [`ejecuciones_captura.json`](calidad/evidencia/ejecuciones_captura.json). La ventana son los {DIAS} días completos anteriores a la consulta ({disp['desde']} a {disp['hasta']}, UTC); el día de la consulta no cuenta porque su ejecución podía no haber ocurrido.

- **Esperadas:** una por día, porque el cron es diario (`23 12 * * *`). Total: {disp['esperadas']}.
- **Asignación de día:** GitHub inicia las ejecuciones programadas con horas de retraso (la del 23 de noviembre empezó pasada la medianoche UTC). Cada ejecución se asigna al día de su hora programada: fecha de creación menos 12:23 h.
- **Éxito:** al menos una ejecución programada de ese día con conclusión `success`. Un día sin ejecución cuenta como fallido. Las ejecuciones manuales no cuentan.

| Día programado | Ejecuciones | Conclusión | Exitoso |
| --- | --- | --- | --- |
{detalle_disp}

### Completitud de la capa Oro

Sobre `datos/publicado/e3/oro_inventario.csv` ({comp['filas']:,} filas). Campos obligatorios: los que [`src/contrato_oro.py`](../../src/contrato_oro.py) exige en toda fila ({', '.join(f'`{c}`' for c in OBLIGATORIOS)}), más `precio_observado_mxn` y `url` en las ofertas comerciales, y `clave_issste_verificada`, `unidad` y `nivel_atencion` en las filas ISSSTE. Las filas ISSSTE no llevan precio por diseño (la fuente no lo publica), así que el precio no se exige ahí. No cuentan los campos opcionales por definición del diccionario (`vendedor`, `tienda_imdent` y los de vínculo en ofertas).

**Límite de esta medición.** Casi todos estos campos son los que el contrato Oro exige antes de publicar, y la publicación se detiene ante una sola violación. Por eso, sobre el dataset publicado, la cifra prácticamente no puede bajar de 100 %: confirma que el contrato se aplicó, no mide cuánto de lo capturado llega completo. Las ofertas que quedaron en cuarentena (sin precio o con estructura ambigua) no entran en este cálculo; su proporción está en `diagnostico_faltantes.csv` de cada corrida.

| Tipo de fila | Campo | Evaluadas | No vacías | Proporción |
| --- | --- | --- | --- | --- |
{detalle_comp}

### Cobertura de pruebas

`coverage` {cob['meta']['version'] if cob else ''} con medición de ramas sobre `src/` y `scripts/`; el resultado completo está en [`cobertura.json`](calidad/evidencia/cobertura.json). No se excluyó ningún archivo de esas carpetas. Quedan fuera del alcance la app `consultorio/` (TypeScript, con sus propias pruebas Vitest y Playwright) y los notebooks de `laboratorio/`.

### Secretos

No están instalados `gitleaks` ni `trufflehog`; por decisión del equipo se usó un escáner propio documentado, [`scripts/escanear_secretos.py`](../../scripts/escanear_secretos.py), con reglas del estilo de las de gitleaks ({', '.join(sec['reglas']) if sec else ''}). Recorre todos los blobs alcanzables desde cualquier rama o tag (`git rev-list --all --objects`). No imprime valores: reporta regla, archivo, commit y los primeros 8 caracteres del SHA-256 del valor. Los hallazgos en [`secretos.json`](calidad/evidencia/secretos.json) clasificados como «valor de prueba declarado» son credenciales ficticias en archivos de prueba ({', '.join(sorted({f"`{h['archivo']}`" for h in sec['hallazgos'] if h['clasificacion'] == 'valor_de_prueba_declarado'})) if sec else ''}), con la palabra «prueba», «e2e» o «test» en el valor, o en la línea dentro de un archivo de prueba. Límite: un escáner por patrones no detecta secretos con formato desconocido.

### Hallazgos de auditoría

El equipo no recibió el reporte de auditoría de otro equipo que pedía la E2. Sin ese reporte no hay hallazgos que cerrar ni contar, y el criterio no se puede verificar. No se reconstruyó un reporte. Ver [cierre-auditoria.md](calidad/cierre-auditoria.md).

### Reproducibilidad

[`scripts/verificar_reproducibilidad.py`](../../scripts/verificar_reproducibilidad.py) clona el commit en una carpeta temporal, crea un entorno virtual nuevo, instala `requirements-e3.txt`, corre `src.e1`, `publicar_dataset_e3`, `analisis_multivariado_e3` y las pruebas, y compara huellas SHA-256 con lo versionado. Resultado detallado en [`reproducibilidad.json`](calidad/evidencia/reproducibilidad.json). Es un clon en la misma máquina (Windows, Python {rep['python_anfitrion'] if rep else ''}); no prueba otro sistema operativo.

## Plan para los criterios que no cumplen

{m['plan']}
"""
    DOCUMENTO.write_text(texto, encoding='utf-8', newline='\n')


def principal(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--sin-red', action='store_true', help='reutiliza ejecuciones_captura.json')
    parser.add_argument('--salida-ventana', type=Path, metavar='DIRECTORIO_NUEVO',
                        help='guarda evidencia de disponibilidad en otro directorio y conserva la solicitud')
    args = parser.parse_args(argv)
    ruta_ejec = EVIDENCIA / 'ejecuciones_captura.json'
    if args.sin_red:
        registro = json.loads(ruta_ejec.read_text(encoding='utf-8'))
    else:
        registro = obtener_ejecuciones()
    if args.salida_ventana:
        args.salida_ventana.mkdir(parents=True, exist_ok=False)
        ventana = disponibilidad(registro)
        for nombre, datos in [('ejecuciones_captura.json', registro), ('disponibilidad.json', ventana)]:
            (args.salida_ventana / nombre).write_text(
                json.dumps(datos, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
        print(f"disponibilidad {ventana['exitosas']}/{ventana['esperadas']} = {ventana['proporcion']:.3f}")
        return
    EVIDENCIA.mkdir(parents=True, exist_ok=True)
    if not args.sin_red:
        ruta_ejec.write_text(json.dumps(registro, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    secretos = _leer('secretos.json')
    reproducibilidad = _leer('reproducibilidad.json')
    medicion = {
        'fecha': dt.date.today().isoformat(),
        'fecha_disponibilidad': registro.get('fecha_consulta') or registro['consultado_utc'][:10],
        'fecha_secretos': (secretos.get('fecha_utc', '')[:10] if secretos else ''),
        'cambios_sin_escanear': cambios_desde(secretos['commit_escaneado']) if secretos else [],
        'cambios_sin_reproducir': cambios_desde(reproducibilidad['commit']) if reproducibilidad else [],
        'disponibilidad': disponibilidad(registro),
        'completitud': completitud(),
        'cobertura': _leer('cobertura.json'),
        'secretos': secretos,
        'reproducibilidad': reproducibilidad,
    }
    plan = EVIDENCIA / 'plan_sello.md'
    medicion['plan'] = plan.read_text(encoding='utf-8').strip() if plan.exists() else 'Sin plan registrado.'
    resumen = {k: v for k, v in medicion.items() if k not in ('cobertura', 'secretos', 'reproducibilidad', 'plan')}
    resumen['cobertura_total'] = medicion['cobertura']['totals']['percent_covered'] if medicion['cobertura'] else None
    (EVIDENCIA / 'sello.json').write_text(json.dumps(resumen, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    escribir_documento(medicion)
    d, c = medicion['disponibilidad'], medicion['completitud']
    print(f"disponibilidad {d['exitosas']}/{d['esperadas']} = {d['proporcion']:.3f}; "
          f"completitud {c['proporcion_celdas']:.4f}; cobertura {resumen['cobertura_total']}")


if __name__ == '__main__':
    principal()
