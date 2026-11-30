"""Recortes de HTML que dan el mismo resultado que analizar la página completa.

`html.parser` lee en orden: un comentario termina en `-->` y el contenido de `<script>`
y `<style>` es texto hasta su etiqueta de cierre (ahí `<!--` o `<article` no significan
nada). La expresión de abajo recorre la página de izquierda a derecha con esas mismas
reglas, así que un bloque dentro de un comentario no se toma como real, ni un comentario
dentro de un script se toma como comentario.

Si queda algo sin cerrar (un `<!--` sin `-->` o un `<script` sin `</script>`), las
funciones devuelven None y quien las llama analiza el documento completo.
"""
import re

TOKEN = re.compile(r'<!--.*?-->|<(script|style)\b[^>]*>.*?</\1\s*>', re.S | re.I)
ARTICULO = re.compile(r'<article\b.*?</article\s*>', re.S | re.I)


def _sin_cerrar(texto):
    bajo = texto.lower()
    return '<!--' in bajo or '<script' in bajo or '<style' in bajo


def bloques_script(html):
    """Elementos <script> reales (fuera de comentarios), o None si no es seguro recortar."""
    bloques, resto, inicio = [], [], 0
    for token in TOKEN.finditer(html):
        resto.append(html[inicio:token.start()])
        inicio = token.end()
        if (token.group(1) or '').lower() == 'script':
            bloques.append(token.group(0))
    resto.append(html[inicio:])
    return None if _sin_cerrar(''.join(resto)) else bloques


def fragmento_articulos(html):
    """Elementos <article> sin comentarios, scripts ni estilos, o None si no es seguro.

    Quitar scripts y estilos de una tarjeta no cambia la extracción, que solo lee el
    título, el enlace y los precios. Con anidamiento de <article> también devuelve None.
    """
    limpio = TOKEN.sub('', html)
    if _sin_cerrar(limpio):
        return None
    partes = ARTICULO.findall(limpio)
    if not partes or any(p.lower().count('<article') != 1 for p in partes):
        return None
    return ''.join(partes)
