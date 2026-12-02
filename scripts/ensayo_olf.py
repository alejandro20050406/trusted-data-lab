"""Genera un lote sintético aislado y recorre captura, capas y tablero sin red."""

import argparse
import json
import subprocess
from pathlib import Path
from unittest.mock import patch

from scripts import captura_dental, captura_imdent
from scripts.analisis_multivariado_e3 import principal as generar_tablero
from scripts.manifiesto_candidato import huella
from src.catalogo_imdent import TIENDAS
from src.e1 import ejecutar


def _captura(lote):
    ficha = ('<html><body><p>Precio $240.00 MXN</p>'
             '<script type="application/ld+json">{"@type":"Product","name":"Resina demo",'
             '"offers":{"@type":"Offer","priceCurrency":"MXN","price":240}}</script>'
             '<a href="mailto:prueba@example.invalid">Contacto de prueba</a></body></html>')
    robots = (b'User-agent: *\nAllow: /\n', 'text/plain', 'https://demo.example.invalid/robots.txt')
    fuente = {'id': 'fuente_sintetica', 'url': 'https://demo.example.invalid/ficha',
              'marcador': 'Resina demo'}
    with patch.object(captura_dental, 'obtener', side_effect=[robots, (ficha.encode(), 'text/html', fuente['url'])]):
        entradas = captura_dental.capturar(lote / 'dental' / 'demo', [fuente])
    if entradas[0]['estado'] != 'ok':
        raise ValueError('Falló la ficha sintética')
    for grupo, tienda in enumerate(TIENDAS[:3]):
        base = 'https://imdent.com/stores/' + tienda
        tarjetas = []
        for categoria, producto in enumerate(('Resina', 'Guantes', 'Algodón', 'Cubrebocas')):
            cantidad = 9 + (grupo + 2 * categoria) % 5
            for numero in range(cantidad):
                sufijo = f'{10 ** (numero % 3)} g' + ' dental' * (numero % 4)
                precio = 47 + (numero + 3) ** 2 * (grupo + 1) + 5 * categoria
                monto = '' if (grupo, categoria, numero) == (0, 0, 0) else f'{precio},00 MXN'
                codigo = f'demo-{categoria}-{numero}'
                tarjetas.append(
                    f'<article data-view="list" id="{codigo}"><a href="{base}/products/{codigo}">'
                    f'<h3>{producto} {sufijo}</h3></a><p><span class="font-bold">{monto}</span></p>'
                    '<input name="email" value="prueba@example.invalid"></article>'
                )
        encabezado = json.dumps({'hasOfferCatalog': {'numberOfItems': len(tarjetas)}})
        pagina = f'<script type="application/ld+json">{encabezado}</script>' + ''.join(tarjetas)
        respuestas = [robots, (pagina.encode(), 'text/html', base + '?view=list')]
        with patch.object(captura_imdent, 'obtener', side_effect=respuestas):
            if not captura_imdent.capturar(lote / 'catalogo' / tienda, base=base):
                raise ValueError(f'Falló la página sintética {grupo}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--salida', type=Path, required=True)
    destino = parser.parse_args().salida
    destino.mkdir(parents=True, exist_ok=False)
    lote = destino / 'bronce-sintetico'
    _captura(lote)
    capas = destino / 'capas'
    resumen = ejecutar(lote / 'dental', capas, imdent_bronce=lote / 'catalogo')
    if resumen['cuarentena'] != 1:
        raise ValueError('Pandera no aisló el registro sintético sin precio')
    oro = capas / 'oro_inventario.csv'
    tablero = destino / 'mapa-pca.json'
    generar_tablero(['--solo-tablero', '--entrada', str(oro), '--tablero', str(tablero)])
    datos = json.loads(tablero.read_text(encoding='utf-8'))
    if datos['sha256_entrada'] != huella(oro):
        raise ValueError('El candidato no coincide con su Oro sintético')
    manifest = {
        'entorno': 'ensayo sintético local sin red',
        'sha_base': subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
        'sha256_script': huella(__file__),
        'corte_utc': datos['fecha_corte_datos'],
        'unidades': datos['n_unidades'],
        'puerta': resumen,
        'huellas': {r.relative_to(destino).as_posix(): huella(r)
                    for r in sorted(destino.rglob('*')) if r.is_file()},
    }
    (destino / 'manifiesto.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    print(f"Ensayo local: {datos['n_unidades']} unidades, {resumen['cuarentena']} en cuarentena")


if __name__ == '__main__':
    main()
