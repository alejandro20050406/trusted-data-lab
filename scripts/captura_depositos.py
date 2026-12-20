"""Captura catálogos públicos como fichas Bronce minimizadas."""
import datetime as dt
import hashlib
import html
import json
import re
import time
import urllib.robotparser
from urllib.parse import urljoin, urlsplit

from bs4 import BeautifulSoup
from scripts.captura_dental import (AGENTE, AccesoRechazado, RedInalcanzable, codigo_rechazo, obtener, permitido,
                                    red_inalcanzable)
from src.bronce_comercial import CONTACTO, CONTACTO_EN_RUTA, texto_comercial

FUENTES = {
    'dentist_depot': 'https://dentistdepot.mx/deposito-dental/',
    'todo_dental': 'https://www.tododental.com.mx/collections/all',
}


def extraer(datos, fuente, pagina):
    soup = BeautifulSoup(datos, 'html.parser')
    tarjetas = soup.select('div.product.type-product') if fuente == 'dentist_depot' else soup.select('.product-item__info-inner')
    if not tarjetas:
        raise ValueError('Página sin tarjetas reconocibles')
    filas = []
    for tarjeta in tarjetas:
        titulo = tarjeta.select_one('h2.product-title a') if fuente == 'dentist_depot' else tarjeta.select_one('a.product-item__title')
        precio = tarjeta.select_one('.price ins') or tarjeta.select_one('.price') if fuente == 'dentist_depot' else tarjeta.select_one('.price-list .price')
        if not titulo or not titulo.get('href'):
            raise ValueError('Tarjeta sin nombre o enlace')
        nombre = CONTACTO.sub('[dato omitido]', titulo.get_text(' ', strip=True)).strip()
        enlace = urljoin(pagina, titulo['href'])
        if (not nombre or not texto_comercial(urlsplit(enlace).path, CONTACTO_EN_RUTA)
                or urlsplit(enlace).hostname != urlsplit(pagina).hostname):
            raise ValueError('Producto con nombre o dominio inválido')
        texto = precio.get_text(' ', strip=True) if precio else ''
        cantidades = re.findall(r'\$\s*([\d,]+(?:\.\d{1,2})?)', texto)
        valor = float(cantidades[0].replace(',', '')) if len(cantidades) == 1 else None
        filas.append((nombre, enlace, valor))
    siguiente = soup.select_one('a.next, a[rel~=next]')
    siguiente = urljoin(pagina, siguiente['href']) if siguiente and siguiente.get('href') else None
    if siguiente and (urlsplit(siguiente).scheme != 'https' or urlsplit(siguiente).hostname != urlsplit(pagina).hostname):
        raise ValueError('Paginación fuera del dominio')
    return filas, siguiente


def capturar(destino, fuente, max_paginas=150):
    destino.mkdir(parents=True, exist_ok=False)
    url = FUENTES[fuente]
    partes = urlsplit(url)
    robots_url = f'{partes.scheme}://{partes.netloc}/robots.txt'
    entradas, paginas, productos = [], set(), set()
    rechazo = None
    sin_red = False
    try:
        robots, tipo, final = obtener(robots_url)
        if tipo != 'text/plain' or final != robots_url:
            raise ValueError('robots.txt no verificable')
        reglas = robots.decode('utf-8', errors='strict')
        parser = urllib.robotparser.RobotFileParser()
        parser.parse(reglas.splitlines())
        pausa = max(1.5, parser.crawl_delay(AGENTE) or 0)
        robots_sha = hashlib.sha256(robots).hexdigest()
        while url:
            if url in paginas or len(paginas) >= max_paginas:
                raise ValueError('Paginación repetida o límite alcanzado')
            if not permitido(reglas, url):
                raise ValueError('robots.txt no permite ' + url)
            paginas.add(url)
            time.sleep(pausa)
            fecha = dt.datetime.now(dt.timezone.utc).isoformat()
            datos, tipo, final = obtener(url)
            if tipo != 'text/html' or final != url:
                raise ValueError('Respuesta o redirección inesperada: ' + url)
            filas, siguiente = extraer(datos, fuente, url)
            for nombre, enlace, precio in filas:
                if enlace in productos:
                    raise ValueError('Producto duplicado durante la captura: ' + enlace)
                productos.add(enlace)
                objeto = {'@type': 'Product', 'name': html.unescape(nombre), 'offers': {'@type': 'Offer', 'priceCurrency': 'MXN', 'price': precio}}
                contenido = ('<html><body><script type="application/ld+json">' + json.dumps(objeto, ensure_ascii=False).replace('<', '\\u003c') + '</script></body></html>\n').encode('utf-8')
                archivo = hashlib.sha256(enlace.encode()).hexdigest() + '.html'
                (destino / archivo).write_bytes(contenido)
                entradas.append({'fuente': fuente, 'url': enlace, 'consultado_utc': fecha, 'estado': 'ok', 'archivo': archivo, 'sha256': hashlib.sha256(contenido).hexdigest(), 'formato': 'html-minimizado-v1', 'agente': AGENTE, 'robots_url': robots_url, 'robots_sha256': robots_sha})
            print(f'{fuente}: página {len(paginas)}, {len(filas)} productos', flush=True)
            url = siguiente
        completa = True
    except (OSError, ValueError, UnicodeError) as error:
        print(f'{fuente}: captura incompleta: {error}', flush=True)
        completa = False
        rechazo = codigo_rechazo(error)
        sin_red = red_inalcanzable(error)
    (destino / 'manifiesto.json').write_text(json.dumps(entradas, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    if rechazo:
        # Un rechazo del sitio no cambia al reintentar y no se evade.
        raise AccesoRechazado(f'{fuente} respondió HTTP {rechazo}')
    if sin_red:
        raise RedInalcanzable(f'{fuente} sin ruta de red (Errno 101)')
    return completa
