"""Cuenta y, solo con --aplicar, redacta contactos en HTML de Bronce ya capturado.

Por defecto hace un recuento (dry-run) y no modifica nada. No reescribe el historial de Git:
con --aplicar solo cambia el árbol de trabajo, y los cambios se versionan en un commit nuevo.

Uso:
    python -m scripts.sanear_bronce_historico [--raiz datos/bronce] [--aplicar] [--salida recuento.json]
"""
import argparse
import json
import re
from pathlib import Path

# Excluye nombres de recurso como logo@2x.png, que no son correos.
CORREO = re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.(?!(?:png|jpe?g|gif|svg|webp|css|js)\b)[A-Za-z]{2,}')
ENLACE = re.compile(r'(?:mailto|tel):[^"\'<>\s]*', re.I)
MARCA = '[contacto-redactado]'


def redactar(texto):
    """Devuelve (texto_limpio, numero_de_redacciones)."""
    texto, n1 = ENLACE.subn(MARCA, texto)
    texto, n2 = CORREO.subn(MARCA, texto)
    return texto, n1 + n2


def recorrer(raiz, aplicar=False):
    resumen = {'archivos_revisados': 0, 'archivos_con_contacto': 0, 'redacciones': 0, 'por_fuente': {}}
    raiz = Path(raiz)
    for ruta in sorted(raiz.rglob('*.html')):
        resumen['archivos_revisados'] += 1
        original = ruta.read_bytes().decode('utf-8', errors='replace')
        limpio, n = redactar(original)
        if not n:
            continue
        resumen['archivos_con_contacto'] += 1
        resumen['redacciones'] += n
        fuente = ruta.relative_to(raiz).parts[0]
        resumen['por_fuente'][fuente] = resumen['por_fuente'].get(fuente, 0) + 1
        if aplicar:
            ruta.write_bytes(limpio.encode('utf-8'))
    resumen['aplicado'] = aplicar
    return resumen


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raiz', default='datos/bronce')
    parser.add_argument('--aplicar', action='store_true')
    parser.add_argument('--salida', type=Path)
    args = parser.parse_args()
    resumen = recorrer(args.raiz, args.aplicar)
    texto = json.dumps(resumen, indent=2, ensure_ascii=False) + '\n'
    if args.salida:
        args.salida.write_text(texto, encoding='utf-8')
    print(texto, end='')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
