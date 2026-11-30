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
        rb'["\']?\s*[:=]\s*["\']([^"\'\s$<>{}]{12,})["\']'),
}

# Archivos de entorno que nunca deberían versionarse (salvo plantillas).
ENV_PROHIBIDO = re.compile(r'(^|/)\.env(\.[^/]*)?$')
ENV_PLANTILLA = re.compile(r'\.(example|sample|template)$')

# Clasificación de hallazgos. Un hallazgo solo deja de contar como secreto expuesto si cae en
# una de estas categorías, que se reportan por separado.
CONTENIDO_TERCEROS = re.compile(r'^datos/bronce/')
MARCA_PRUEBA = re.compile(rb'(?i)(prueba|e2e|test|fake|ficticio|dummy|example|ejemplo|changeme|xxxx)')
CODIGO_LOCAL_DEPENDENCIAS = re.compile(r'(^|/)(node_modules|\.venv)/')


def _git(*args, entrada=None):
    return subprocess.run(['git', *args], cwd=RAIZ, input=entrada, capture_output=True, check=True).stdout


def blobs():
    """Pares (sha del blob, ruta) únicos alcanzables desde cualquier referencia."""
    vistos = {}
    for linea in _git('rev-list', '--all', '--objects').decode('utf-8', 'replace').splitlines():
        partes = linea.split(' ', 1)
        if len(partes) == 2 and partes[1]:
            vistos.setdefault(partes[0], partes[1])
    tipos = _git('cat-file', '--batch-check=%(objectname) %(objecttype)',
                 entrada='\n'.join(vistos).encode()).decode().splitlines()
    return [(sha, vistos[sha]) for sha, tipo in (t.split() for t in tipos) if tipo == 'blob']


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


def clasificar(ruta, valor, contexto):
    if CONTENIDO_TERCEROS.search(ruta):
        return 'contenido_de_terceros_capturado'
    if CODIGO_LOCAL_DEPENDENCIAS.search(ruta):
        return 'dependencia_de_terceros'
    if MARCA_PRUEBA.search(valor) or MARCA_PRUEBA.search(contexto):
        return 'valor_de_prueba_declarado'
    return 'secreto_expuesto'


def primer_commit(sha_blob):
    salida = _git('log', '--all', '--reverse', f'--find-object={sha_blob}', '--format=%h %cs').decode().split('\n')
    return salida[0].strip() if salida and salida[0].strip() else ''


def escanear():
    lista = blobs()
    hallazgos, bytes_leidos = [], 0
    for sha, ruta, contenido in leer_blobs(lista):
        bytes_leidos += len(contenido)
        if ENV_PROHIBIDO.search(ruta) and not ENV_PLANTILLA.search(ruta):
            hallazgos.append({'regla': 'archivo_env_versionado', 'archivo': ruta, 'blob': sha,
                              'huella_valor': '', 'clasificacion': 'secreto_expuesto'})
        for regla, patron in REGLAS.items():
            for m in patron.finditer(contenido):
                valor = m.group(1) if m.groups() else m.group(0)
                inicio = contenido.rfind(b'\n', 0, m.start()) + 1
                fin = contenido.find(b'\n', m.end())
                contexto = contenido[inicio:fin if fin != -1 else len(contenido)][:400]
                hallazgos.append({
                    'regla': regla, 'archivo': ruta, 'blob': sha,
                    'huella_valor': hashlib.sha256(valor).hexdigest()[:8],
                    'clasificacion': clasificar(ruta, valor, contexto),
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
        'blobs_revisados': len(lista),
        'bytes_revisados': bytes_leidos,
        'reglas': sorted(REGLAS) + ['archivo_env_versionado'],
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
        args.salida.write_text(texto, encoding='utf-8')
    print(f"blobs: {resultado['blobs_revisados']}; hallazgos: {resultado['hallazgos_por_clasificacion']}; "
          f"secretos expuestos: {resultado['secretos_expuestos']}")
    return 1 if resultado['secretos_expuestos'] else 0


if __name__ == '__main__':
    sys.exit(principal())
