"""Reconstruye evidencia comercial con los únicos campos que consume el pipeline."""

import html
import json
import re
from urllib.parse import unquote, urlsplit

from src.catalogo_imdent import extraer_listado, metadatos_pagina
from src.dentalink import extraer_precio_principal


CONTACTO_EXPLICITO = r'mailto:|tel:|(?:https?://)?(?:wa\.me|api\.whatsapp\.com)/|[^\s@]+@[^\s@]+\.[^\s@]+'
CONTACTO = re.compile(CONTACTO_EXPLICITO + r'|(?<!\d)(?:\+?\d[ .()/-]*){10,15}(?!\d)', re.I)
CONTACTO_EN_RUTA = re.compile(CONTACTO_EXPLICITO + r'|/(?:\+?\d[- .()]*){10,15}/?$', re.I)
IDENTIFICADOR_UUID = re.compile(r'(?:[a-z-]+-)?[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}', re.I)


def texto_comercial(valor, patron=CONTACTO):
    texto = unquote(html.unescape(valor))
    return '' if patron.search(texto) else valor


def _json_ld(objeto):
    datos = json.dumps(objeto, ensure_ascii=False).replace('<', '\\u003c')
    return f'<script type="application/ld+json">{datos}</script>'


def ficha_minima(datos, fuente):
    from src.e1 import extraer_producto

    texto = datos.decode('utf-8')
    producto = extraer_producto(texto)
    nombre = html.escape(texto_comercial(producto['producto']))
    oferta = {'priceCurrency': producto['moneda'] if producto['moneda'] == 'MXN' else '',
              '@type': 'Offer', 'price': producto['precio']}
    ficha = _json_ld({'@type': 'Product', 'name': html.unescape(nombre), 'offers': oferta})
    if fuente == 'dentalink_market':
        detalle = extraer_precio_principal(texto, producto['producto'], producto['moneda'])
        vendedor = html.escape(texto_comercial(detalle['vendedor']))
        if not vendedor:
            raise ValueError('La ficha contiene un vendedor no apto para conservar')
        estado = 'Sin stock por ahora' if detalle['disponibilidad'] == 'sin_stock' else ''
        ficha += (f'<section><h1>{nombre}</h1><a href="/mx/depositos/oferta">'
                  f'Vendido y despachado por <b>{vendedor}</b></a>'
                  '<div class="ha-card sticky"><span class="ha-num font-bold">'
                  f'${detalle["precio"]:.2f}</span>{estado}</div></section>')
    return f'<html><body>{ficha}</body></html>\n'.encode('utf-8')


def catalogo_minimo(datos, base, url):
    texto = datos.decode('utf-8')
    total, siguiente = metadatos_pagina(texto, url)
    filas = extraer_listado(texto, base)
    partes = [_json_ld({'hasOfferCatalog': {'numberOfItems': total}})]
    for fila in filas:
        nombre = html.escape(texto_comercial(fila['producto']))
        identificador = fila['registro_origen']
        if not IDENTIFICADOR_UUID.fullmatch(identificador):
            identificador = texto_comercial(identificador)
        identificador = html.escape(identificador, quote=True)
        enlace = html.escape(texto_comercial(urlsplit(fila['url']).path, CONTACTO_EN_RUTA), quote=True)
        precio = (f'{fila["precio"]:.2f}'.replace('.', ',') + ' MXN'
                  if fila['precio'] is not None else '')
        partes.append(f'<article data-view="list" id="{identificador}">'
                      f'<a href="{enlace}"><h3>{nombre}</h3></a>'
                      f'<p><span class="font-bold">{precio}</span></p></article>')
    if siguiente:
        query = html.escape(urlsplit(siguiente).query, quote=True)
        partes.append(f'<a href="?{query}">Página siguiente</a>')
    return ('\n'.join(partes) + '\n').encode('utf-8'), len(filas), total, siguiente
