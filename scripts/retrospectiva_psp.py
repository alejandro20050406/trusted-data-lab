"""Retrospectiva PSP E0 a E3 desde los registros individuales de `calidad/`.

Uso:
    python -m scripts.retrospectiva_psp

Lee `calidad/tiempo-*.csv` y `calidad/defectos-*.csv` tal como están (no los modifica) y
escribe `docs/E3/calidad/retrospectiva-psp.md` y `docs/E3/calidad/evidencia/psp.json`.
Solo calcula lo que los registros permiten; lo que no se puede calcular se declara.
"""
import csv
import datetime as dt
import json
import re
import subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
CALIDAD = RAIZ / 'calidad'
DOCUMENTO = RAIZ / 'docs' / 'E3' / 'calidad' / 'retrospectiva-psp.md'
EVIDENCIA = RAIZ / 'docs' / 'E3' / 'calidad' / 'evidencia' / 'psp.json'

# Ventanas por fecha de entrega oficial del PDF del proyecto (E0 6 nov, E1 13 nov, E2 23 nov, E3 30 nov).
ETAPAS = [('E0', dt.date(2026, 11, 6)), ('E1', dt.date(2026, 11, 13)), ('E2', dt.date(2026, 11, 23)),
          ('E3', dt.date(2026, 11, 30))]
MESES = {'enero': 1, 'febrero': 2, 'marzo': 3, 'abril': 4, 'mayo': 5, 'junio': 6, 'julio': 7, 'agosto': 8,
         'septiembre': 9, 'octubre': 10, 'noviembre': 11, 'diciembre': 12}
COLUMNAS_PSP_TIEMPO = ['minutos_estimados', 'fase', 'interrupciones_min']
COLUMNAS_PSP_DEFECTO = ['tipo', 'fase_inyeccion', 'fase_eliminacion', 'minutos_correccion']


def leer_fecha(texto, anio=2026):
    """Acepta ISO (2026-11-25) y la forma escrita del registro de Ángel (12 de noviembre 2026)."""
    texto = (texto or '').strip().lower()
    try:
        return dt.date.fromisoformat(texto), 'iso'
    except ValueError:
        pass
    m = re.match(r'(\d{1,2}) de ([a-z]+)(?: (?:de )?(\d{4}))?$', texto)
    if m and m.group(2) in MESES:
        return dt.date(int(m.group(3) or anio), MESES[m.group(2)], int(m.group(1))), 'texto'
    return None, 'ilegible'


def etapa(fecha):
    for nombre, fin in ETAPAS:
        if fecha <= fin:
            return nombre
    return 'posterior'


def leer_csv(ruta):
    with open(ruta, encoding='utf-8-sig', newline='') as f:
        lector = csv.DictReader(f)
        filas = [(numero, fila) for numero, fila in enumerate(lector, start=2)
                 if any((v or '').strip() for v in fila.values())]
        return lector.fieldnames, filas


def commits_por_autor_y_etapa():
    salida = subprocess.run(['git', 'log', '--no-merges', '--format=%an|%cs', 'origin/main'], cwd=RAIZ,
                            capture_output=True, text=True).stdout
    conteo = {}
    for linea in salida.splitlines():
        autor, fecha = linea.rsplit('|', 1)
        if 'github-actions' in autor:
            continue
        persona = 'Adrián' if 'adrian' in autor.lower() else ('Ángel' if 'angel' in autor.lower() else autor)
        clave = (persona, etapa(dt.date.fromisoformat(fecha)))
        conteo[clave] = conteo.get(clave, 0) + 1
    return conteo


def analizar():
    personas = {'Adrián': 'adrian', 'Ángel': 'angel'}
    resultado = {'tiempo': {}, 'defectos': {}, 'calidad_registro': [], 'columnas': {}}
    for persona, clave in personas.items():
        campos_t, tiempos = leer_csv(CALIDAD / f'tiempo-{clave}.csv')
        campos_d, defectos = leer_csv(CALIDAD / f'defectos-{clave}.csv')
        resultado['columnas'][persona] = {'tiempo': campos_t, 'defectos': campos_d}
        for registro, filas, tipo in ((resultado['tiempo'], tiempos, 'tiempo'),
                                      (resultado['defectos'], defectos, 'defectos')):
            for numero, fila in filas:
                fecha, formato = leer_fecha(fila['fecha'])
                if formato != 'iso':
                    resultado['calidad_registro'].append(
                        f'`calidad/{tipo}-{clave}.csv` línea {numero}: fecha «{fila["fecha"].strip()}» no está en ISO 8601'
                        + ('' if fecha else ' y no se pudo leer'))
                if not fecha:
                    continue
                e = etapa(fecha)
                if tipo == 'tiempo':
                    minutos = float(fila['minutos'])
                    registro.setdefault((persona, e), {'registros': 0, 'minutos': 0.0})
                    registro[(persona, e)]['registros'] += 1
                    registro[(persona, e)]['minutos'] += minutos
                else:
                    estado = (fila.get('estado') or '').strip().lower()
                    registro.setdefault((persona, e), {'registros': 0, 'cerrados': 0, 'abiertos': 0, 'archivos': []})
                    r = registro[(persona, e)]
                    r['registros'] += 1
                    abierto = estado in ('en revisión', 'en revision', 'abierto', '')
                    r['abiertos' if abierto else 'cerrados'] += 1
                    r['archivos'].append((fila.get('archivo') or '').strip())
    resultado['commits'] = commits_por_autor_y_etapa()
    return resultado


def _num(v, decimales=0):
    return f'{v:,.{decimales}f}'


def narrativa(resultado):
    """Una línea por etapa con los conteos calculados, más una lectura fija que el equipo revisa contra ellos."""
    t, d, c = resultado['tiempo'], resultado['defectos'], resultado['commits']

    def suma(tabla, etapa_, campo=None):
        return sum((v[campo] if campo else v) for (_, e), v in tabla.items() if e == etapa_)

    lineas = []
    for e in [nombre for nombre, _ in ETAPAS]:
        minutos, defectos, commits = suma(t, e, 'minutos'), suma(d, e, 'registros'), suma(c, e)
        quienes = sorted({p for (p, et), v in t.items() if et == e and v['minutos']})
        lineas.append(
            f"- **{e}:** {minutos:,.0f} min registrados ({', '.join(quienes) if quienes else 'nadie registró tiempo'}), "
            f"{defectos} defectos y {commits} commits.")
    lineas.append(
        '- **Lectura:** en E0 no hay registros ni commits fechados antes del 7 de noviembre (el tag `e0` está en un '
        'commit del 8). En E2 hay commits pero ningún registro de tiempo ni de defectos: ese trabajo existe en git y no '
        'en PSP. En E3 el registro de tiempo de Ángel se vuelve detallado (una fila por tarea, con minutos y alcance) y '
        'los defectos de ambos traen archivo, causa y corrección verificable; Adrián registra defectos de E3 pero no '
        'tiempo. Ninguna etapa tiene estimaciones. Con estos datos no se puede afirmar que la productividad o la calidad '
        'del proceso hayan mejorado; solo que los registros de E3 están mejor documentados que los anteriores.')
    return '\n'.join(lineas)


def escribir(resultado):
    etapas = [e for e, _ in ETAPAS]
    personas = ['Adrián', 'Ángel']
    filas_t, filas_d, filas_c = [], [], []
    for p in personas:
        for e in etapas:
            t = resultado['tiempo'].get((p, e), {'registros': 0, 'minutos': 0})
            d = resultado['defectos'].get((p, e), {'registros': 0, 'cerrados': 0, 'abiertos': 0})
            c = resultado['commits'].get((p, e), 0)
            filas_t.append(f"| {p} | {e} | {t['registros']} | {_num(t['minutos'])} | {_num(t['minutos'] / 60, 1)} |")
            densidad = f"{d['registros'] / (t['minutos'] / 60):.2f}" if t['minutos'] else 'no calculable (sin tiempo)'
            filas_d.append(f"| {p} | {e} | {d['registros']} | {d['cerrados']} | {d['abiertos']} | {densidad} |")
            filas_c.append(f'| {p} | {e} | {c} |')
    total_min = {p: sum(v['minutos'] for (q, _), v in resultado['tiempo'].items() if q == p) for p in personas}
    total_def = {p: sum(v['registros'] for (q, _), v in resultado['defectos'].items() if q == p) for p in personas}
    cruces_persona_etapa = {(persona, e) for persona in personas for e in etapas}
    con_tiempo = cruces_persona_etapa.intersection(resultado['tiempo'])
    con_defectos = cruces_persona_etapa.intersection(resultado['defectos'])
    cobertura = {
        'cruces_persona_etapa': len(cruces_persona_etapa),
        'con_tiempo': len(con_tiempo),
        'con_defectos': len(con_defectos),
        'con_ambos': len(con_tiempo & con_defectos),
    }
    abiertos = [(p, e) for (p, e), v in resultado['defectos'].items() if v['abiertos']]
    faltan_t = sorted(set(COLUMNAS_PSP_TIEMPO) - set(resultado['columnas']['Adrián']['tiempo']))
    faltan_d = sorted(set(COLUMNAS_PSP_DEFECTO) - set(resultado['columnas']['Adrián']['defectos']))
    cambios = narrativa(resultado)
    calidad = '\n'.join(f'- {c}' for c in resultado['calidad_registro']) or '- Ninguno.'
    texto = f"""# Retrospectiva PSP, E0 a E3

> Generado por `python -m scripts.retrospectiva_psp` desde `calidad/tiempo-*.csv` y `calidad/defectos-*.csv`, sin modificarlos. Las etapas se asignan por fecha de entrega oficial: E0 hasta el 6 de noviembre, E1 del 7 al 13, E2 del 14 al 23 y E3 del 24 al 30 de noviembre de 2026.

## Qué permiten calcular los registros

Los registros tienen las columnas `{', '.join(resultado['columnas']['Adrián']['tiempo'])}` (tiempo) y `{', '.join(resultado['columnas']['Adrián']['defectos'])}` (defectos). Faltan las columnas que PSP necesita: {', '.join(f'`{c}`' for c in faltan_t)} en tiempo y {', '.join(f'`{c}`' for c in faltan_d)} en defectos. Por eso:

| Métrica PSP pedida | Estado |
| --- | --- |
| Exactitud de las estimaciones de tiempo | **No calculable.** No se registró ningún tiempo estimado. |
| Defectos inyectados por fase | **No calculable.** No se registró la fase de inyección. |
| Defectos eliminados por fase | **No calculable.** No se registró la fase de eliminación. |
| Rendimiento (yield) de las revisiones | **No calculable.** Requiere saber qué defectos encontró cada revisión y cuáles escaparon. |
| Tiempo y defectos por etapa | Calculado abajo. |

Las estimaciones, fases y revisiones históricas requieren registros contemporáneos.

## Cobertura por persona y etapa

Entre los {cobertura['cruces_persona_etapa']} cruces posibles, {cobertura['con_tiempo']} tienen tiempo, {cobertura['con_defectos']} tienen defectos y {cobertura['con_ambos']} tienen ambos tipos de apunte. Un cruce sin apuntes indica una brecha de registro.

## Tiempo registrado por etapa

| Integrante | Etapa | Registros | Minutos | Horas |
| --- | --- | --- | --- | --- |
{chr(10).join(filas_t)}

Total registrado: Adrián {_num(total_min['Adrián'])} min, Ángel {_num(total_min['Ángel'])} min.

## Defectos registrados por etapa

«Cerrados» incluye los estados Corregido y Documentado; «abiertos», En revisión. La densidad es defectos por hora registrada en la misma etapa y persona; solo es comparable si el tiempo registrado cubre el trabajo real.

| Integrante | Etapa | Defectos | Cerrados | Abiertos | Defectos por hora |
| --- | --- | --- | --- | --- | --- |
{chr(10).join(filas_d)}

Total: Adrián {total_def['Adrián']}, Ángel {total_def['Ángel']}. Quedan abiertos defectos en: {', '.join(f'{p} {e}' for p, e in sorted(abiertos)) or 'ninguna etapa'}.

## Actividad en git por etapa (contexto, no es tiempo PSP)

Commits sin merges en `origin/main`, excluidos los del bot de captura. Sirve para ver si el registro de tiempo cubre el trabajo hecho.

| Integrante | Etapa | Commits |
| --- | --- | --- |
{chr(10).join(filas_c)}

## Cómo cambiaron de E0 a E3

{cambios}

## Problemas de calidad del propio registro

{calidad}

## Formato mínimo para registrar desde ahora

Se agregan plantillas vacías en [`calidad/plantilla-tiempo-psp.csv`](../../../calidad/plantilla-tiempo-psp.csv) y [`calidad/plantilla-defectos-psp.csv`](../../../calidad/plantilla-defectos-psp.csv). Los registros actuales no se modifican.

- Tiempo: asignar un `id_actividad` y registrar la estimación antes de empezar. Anotar minutos netos e interrupciones por separado, fase, fecha ISO 8601 y evidencia. Para cada revisión, asignar `id_revision` y registrar el resultado, incluso si no se detectaron defectos.
- Defectos: asignar un `id_defecto` estable, enlazar actividad y revisión cuando se conozcan, registrar tipo, fases de inyección, detección y eliminación, minutos de corrección, estado y evidencia. Dejar sin valor las fases que no se puedan determinar.

Con eso se calcula: exactitud de estimación = minutos reales / estimados por tarea; defectos inyectados y eliminados por fase; y rendimiento de revisión = defectos eliminados en revisión / (eliminados en revisión + los que escaparon a fases posteriores).

## Uso de IA

Claude Code asistió en la primera versión del script y el informe. Codex asistió en el cálculo de cobertura del cierre E4. Los registros son de cada integrante.
"""
    DOCUMENTO.parent.mkdir(parents=True, exist_ok=True)
    DOCUMENTO.write_text(texto, encoding='utf-8', newline='\n')
    serializable = {
        'cobertura': cobertura,
        'tiempo': {f'{p}|{e}': v for (p, e), v in resultado['tiempo'].items()},
        'defectos': {f'{p}|{e}': {k: v for k, v in d.items() if k != 'archivos'} for (p, e), d in resultado['defectos'].items()},
        'commits': {f'{p}|{e}': v for (p, e), v in resultado['commits'].items()},
        'calidad_registro': resultado['calidad_registro'],
    }
    EVIDENCIA.parent.mkdir(parents=True, exist_ok=True)
    EVIDENCIA.write_text(json.dumps(serializable, ensure_ascii=False, indent=2, sort_keys=True) + '\n', encoding='utf-8', newline='\n')


def principal():
    escribir(analizar())
    print(f'Escrito {DOCUMENTO.relative_to(RAIZ)}')


if __name__ == '__main__':
    principal()
