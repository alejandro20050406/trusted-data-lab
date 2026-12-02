"""Escaneo de secretos sobre todo el historial git (todas las ramas y tags).

Alternativa documentada a gitleaks/trufflehog cuando no están instalados. Recorre cada
blob único alcanzable desde cualquier referencia (`git rev-list --all --objects`), aplica
patrones del estilo de las reglas por defecto de gitleaks y reporta regla, archivo y commit
donde aparece. **Nunca imprime ni guarda el valor encontrado**: solo los primeros 8
caracteres de su SHA-256, para poder distinguir hallazgos repetidos.

Uso:
    python -m scripts.escanear_secretos --salida docs/E3/calidad/evidencia/secretos.json
"""
import argparse
import datetime as dt
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]

REGLAS = {
    'aws_access_key': re.compile(rb'\b(?:AKIA|ASIA)[0-9A-Z]{16}\b'),
    'github_token': re.compile(rb'\bgh[pousr]_[A-Za-z0-9]{36,}\b'),
    'github_pat': re.compile(rb'\bgithub_pat_[A-Za-z0-9_]{60,}\b'),
    'google_api_key': re.compile(rb'\bAIza[0-9A-Za-z_\-]{35}\b'),
    'slack_token': re.compile(rb'\bxox[baprs]-[0-9A-Za-z\-]{10,}\b'),
    'stripe_live': re.compile(rb'\b(?:sk|rk)_live_[0-9A-Za-z]{20,}\b'),
    'openai_key': re.compile(rb'\bsk-(?:proj-)?[A-Za-z0-9_\-]{32,}\b'),
    'anthropic_key': re.compile(rb'\bsk-ant-[A-Za-z0-9_\-]{20,}\b'),
    'neon_password': re.compile(rb'\bnpg_[A-Za-z0-9]{12,}\b'),
    'clave_privada': re.compile(rb'-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY-----'),
    'jwt': re.compile(rb'\beyJ[A-Za-z0-9_\-]{10,}\.eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}'),
    'url_con_credenciales': re.compile(rb'\b(?:postgres(?:ql)?|mysql|mongodb(?:\+srv)?|redis|amqp)://[^\s:/@"\']+:([^\s@"\']{6,})@'),
    'asignacion_generica': re.compile(
        rb'(?i)\b[A-Z0-9_]*(?:password|passwd|secret|token|api[_-]?key|auth[_-]?key)[A-Z0-9_]*'
        rb'["\']?[ \t]*[:=][ \t]*["\']([^"\'\s<>{}]{8,})["\']'),
}
# Asignación sin comillas (YAML, .env, INI): solo en archivos de configuración, porque en código
# `password: z.string()` sería un falso positivo.
ASIGNACION_SIN_COMILLAS = re.compile(
    rb'(?im)^[ \t]*[A-Z0-9_\-]*(?:password|passwd|secret|token|api[_-]?key|auth[_-]?key)[A-Z0-9_\-]*'
    rb'[ \t]*[:=][ \t]*([^\s"\'#<>{}$]{8,})[ \t]*\r?$')
ARCHIVO_CONFIGURACION = re.compile(r'(\.ya?ml|\.env[^/]*|\.ini|\.toml|\.properties|\.cfg)$')

# Archivos de entorno que nunca deberían versionarse (salvo plantillas).
ENV_PROHIBIDO = re.compile(r'(^|/)\.env(\.[^/]*)?$')
ENV_PLANTILLA = re.compile(r'\.(example|sample|template)$')

# Clasificación de hallazgos. Un hallazgo solo deja de contar como secreto expuesto si cae en
# una de estas categorías, que se reportan por separado.
CONTENIDO_TERCEROS = re.compile(r'^datos/bronce/')
# Palabra completa: «latest» o «attestation» no cuentan como «test».
MARCA_PRUEBA = re.compile(
    rb'(?i)(?<![a-z])(pruebas?|e2e|tests?|fake|ficticio|dummy|example|ejemplo|changeme|xxxx+)(?![a-z])')
# La marca en la línea (no en el valor) solo cuenta dentro de archivos de prueba.
ARCHIVO_PRUEBA = re.compile(r'(^|/)(tests?|e2e)/|\.(test|spec)\.[a-z]+$|(^|/)playwright[^/]*\.config\.[a-z]+$')
CODIGO_LOCAL_DEPENDENCIAS = re.compile(r'(^|/)(node_modules|\.venv)/')
EVIDENCIA_SELLO = 'docs/E3/calidad/evidencia/sello.json'
FECHA_DE_ESCANEO = re.compile(rb'\s*"fecha_secretos"\s*:\s*"\d{4}-\d{2}-\d{2}"\s*,?')


def _git(*args, entrada=None):
    return subprocess.run(['git', *args], cwd=RAIZ, input=entrada, capture_output=True, check=True).stdout


def blobs():
    """Pares (sha del blob, rutas) únicos alcanzables desde cualquier referencia.

    `git rev-list --objects` da una ruta por objeto; para no perder las demás rutas de un mismo
    blob se agregan las de `git log --all --raw`.
    """
    vistos = {}
    for linea in _git('rev-list', '--all', '--objects').decode('utf-8', 'replace').splitlines():
        partes = linea.split(' ', 1)
        if len(partes) == 2 and partes[1]:
            vistos.setdefault(partes[0], set()).add(partes[1])
    crudo = _git('log', '--all', '--raw', '--no-abbrev', '--format=', '-z').decode('utf-8', 'replace').split('\0')
    for i, campo in enumerate(crudo[:-1]):
        if campo.startswith(':') and len(campo.split()) >= 4:
            sha = campo.split()[3]
            if sha in vistos:
                vistos[sha].add(crudo[i + 1])
    tipos = _git('cat-file', '--batch-check=%(objectname) %(objecttype)',
                 entrada='\n'.join(vistos).encode()).decode().splitlines()
    return [(sha, tuple(sorted(vistos[sha]))) for sha, tipo in (t.split() for t in tipos) if tipo == 'blob']


def leer_blobs(lista):
    """Itera (sha, ruta, contenido) usando un solo proceso git cat-file --batch."""
    proceso = subprocess.Popen(['git', 'cat-file', '--batch'], cwd=RAIZ, stdin=subprocess.PIPE,
                               stdout=subprocess.PIPE)
    try:
        for sha, ruta in lista:
            proceso.stdin.write(sha.encode() + b'\n')
            proceso.stdin.flush()
            cabecera = proceso.stdout.readline().split()
            tamano = int(cabecera[2])
            contenido = proceso.stdout.read(tamano)
            proceso.stdout.read(1)
            yield sha, ruta, contenido
    finally:
        proceso.stdin.close()
        proceso.stdout.close()
        proceso.wait()


def clasificar(rutas, valor, contexto):
    """Clasifica un hallazgo. Las excepciones exigen que todas las rutas del blob califiquen."""
    if rutas == (EVIDENCIA_SELLO,) and FECHA_DE_ESCANEO.fullmatch(contexto):
        try:
            dt.date.fromisoformat(valor.decode('ascii'))
        except ValueError:
            pass
        else:
            return 'fecha_de_escaneo'
    if all(CONTENIDO_TERCEROS.search(r) for r in rutas):
        return 'contenido_de_terceros_capturado'
    if all(CODIGO_LOCAL_DEPENDENCIAS.search(r) for r in rutas):
        return 'dependencia_de_terceros'
    if MARCA_PRUEBA.search(valor) or (all(ARCHIVO_PRUEBA.search(r) for r in rutas) and MARCA_PRUEBA.search(contexto)):
        return 'valor_de_prueba_declarado'
    return 'secreto_expuesto'


def primer_commit(sha_blob):
    salida = _git('log', '--all', '--reverse', f'--find-object={sha_blob}', '--format=%h %cs').decode().split('\n')
    return salida[0].strip() if salida and salida[0].strip() else ''


def escanear():
    lista = blobs()
    hallazgos, bytes_leidos = [], 0
    for sha, rutas, contenido in leer_blobs(lista):
        bytes_leidos += len(contenido)
        ruta = rutas[0]
        for r in rutas:
            if ENV_PROHIBIDO.search(r) and not ENV_PLANTILLA.search(r):
                hallazgos.append({'regla': 'archivo_env_versionado', 'archivo': r, 'blob': sha,
                                  'huella_valor': '', 'clasificacion': 'secreto_expuesto'})
        reglas = dict(REGLAS)
        if any(ARCHIVO_CONFIGURACION.search(r) for r in rutas):
            reglas['asignacion_sin_comillas'] = ASIGNACION_SIN_COMILLAS
        for regla, patron in reglas.items():
            for m in patron.finditer(contenido):
                valor = m.group(1) if m.groups() else m.group(0)
                inicio = contenido.rfind(b'\n', 0, m.start()) + 1
                fin = contenido.find(b'\n', m.end())
                contexto = contenido[inicio:fin if fin != -1 else len(contenido)][:400]
                hallazgos.append({
                    'regla': regla, 'archivo': ruta, 'otras_rutas': list(rutas[1:]), 'blob': sha,
                    'huella_valor': hashlib.sha256(valor).hexdigest()[:8],
                    'clasificacion': clasificar(rutas, valor, contexto),
                })
    # Un mismo valor en el mismo archivo cuenta una vez.
    unicos = {}
    for h in hallazgos:
        unicos.setdefault((h['regla'], h['archivo'], h['huella_valor']), h)
    hallazgos = sorted(unicos.values(), key=lambda h: (h['clasificacion'], h['archivo'], h['regla']))
    for h in hallazgos:
        if h['clasificacion'] != 'contenido_de_terceros_capturado':
            h['primer_commit'] = primer_commit(h['blob'])
    por_clase = {}
    for h in hallazgos:
        por_clase[h['clasificacion']] = por_clase.get(h['clasificacion'], 0) + 1
    return {
        'herramienta': 'scripts/escanear_secretos.py (patrones estilo gitleaks)',
        'alcance': 'todos los blobs alcanzables desde git rev-list --all',
        'commit_escaneado': _git('rev-parse', 'HEAD').decode().strip(),
        'fecha_utc': dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds'),
        'blobs_revisados': len(lista),
        'bytes_revisados': bytes_leidos,
        'reglas': sorted(REGLAS) + ['asignacion_sin_comillas', 'archivo_env_versionado'],
        'hallazgos_por_clasificacion': por_clase,
        'secretos_expuestos': por_clase.get('secreto_expuesto', 0),
        'hallazgos': hallazgos,
    }


def principal(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--salida', type=Path)
    args = parser.parse_args(argv)
    resultado = escanear()
    texto = json.dumps(resultado, ensure_ascii=False, indent=2) + '\n'
    if args.salida:
        args.salida.parent.mkdir(parents=True, exist_ok=True)
        args.salida.write_text(texto, encoding='utf-8', newline='\n')
    print(f"blobs: {resultado['blobs_revisados']}; hallazgos: {resultado['hallazgos_por_clasificacion']}; "
          f"secretos expuestos: {resultado['secretos_expuestos']}")
    return 1 if resultado['secretos_expuestos'] else 0


if __name__ == '__main__':
    sys.exit(principal())
