import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.captura_depositos import capturar, extraer


class CapturaDepositosTest(unittest.TestCase):
    def test_dentist_precio_oferta_y_paginacion(self):
        html = b'<div class="product type-product"><h2 class="product-title"><a href="/p">Gasa</a></h2><span class="price"><del>$20</del><ins>$15</ins></span></div><a rel="next" href="/page/2/">Siguiente</a>'
        filas, siguiente = extraer(html, 'dentist_depot', 'https://dentistdepot.mx/deposito-dental/')
        self.assertEqual(filas, [('Gasa', 'https://dentistdepot.mx/p', 15.0)])
        self.assertEqual(siguiente, 'https://dentistdepot.mx/page/2/')

    def test_todo_precio_y_rango_sin_precio_unico(self):
        html = b'<div class="product-item__info-inner"><a class="product-item__title" href="/products/gasa">Gasa</a><div class="price-list"><span class="price">$ 7 - $ 12</span></div></div>'
        filas, _ = extraer(html, 'todo_dental', 'https://www.tododental.com.mx/collections/all')
        self.assertIsNone(filas[0][2])

    def test_codigos_que_parecen_contactos_se_minimizan(self):
        html = b'<div class="product-item__info-inner"><a class="product-item__title" href="/products/fresa">Fresa h41.36.014 7004 pza</a><div class="price-list"><span class="price">$ 7</span></div></div>'
        filas, _ = extraer(html, 'todo_dental', 'https://www.tododental.com.mx/collections/all')
        self.assertIn('[dato omitido]', filas[0][0])

    def test_fallo_de_pagina_no_se_declara_completo(self):
        pagina = b'<div class="product type-product"><h2 class="product-title"><a href="/p">Gasa</a></h2><span class="price">$10</span></div><a rel="next" href="/page/2/">Siguiente</a>'
        respuestas = [(b'User-agent: *\nAllow: /', 'text/plain', 'https://dentistdepot.mx/robots.txt'), (pagina, 'text/html', 'https://dentistdepot.mx/deposito-dental/')]
        with tempfile.TemporaryDirectory() as tmp, patch('scripts.captura_depositos.obtener', side_effect=respuestas + [OSError('503')]), patch('scripts.captura_depositos.time.sleep'):
            self.assertFalse(capturar(Path(tmp) / 'captura', 'dentist_depot'))

    def test_rechazo_403_no_se_reintenta_y_conserva_manifiesto(self):
        import io
        import urllib.error
        from scripts.captura_dental import AccesoRechazado
        rechazo = urllib.error.HTTPError('https://dentistdepot.mx/robots.txt', 403, 'Forbidden', {}, io.BytesIO())
        with tempfile.TemporaryDirectory() as tmp, patch('scripts.captura_depositos.obtener', side_effect=rechazo), patch('scripts.captura_depositos.time.sleep'):
            destino = Path(tmp) / 'captura'
            with self.assertRaises(AccesoRechazado):
                capturar(destino, 'dentist_depot')
            self.assertTrue((destino / 'manifiesto.json').exists())

    def test_sin_ruta_de_red_no_se_reintenta(self):
        import errno
        import urllib.error
        from scripts.captura_dental import RedInalcanzable
        sin_red = urllib.error.URLError(OSError(errno.ENETUNREACH, 'Network is unreachable'))
        with tempfile.TemporaryDirectory() as tmp, patch('scripts.captura_depositos.obtener', side_effect=sin_red), patch('scripts.captura_depositos.time.sleep'):
            destino = Path(tmp) / 'captura'
            with self.assertRaises(RedInalcanzable):
                capturar(destino, 'dentist_depot')
            self.assertTrue((destino / 'manifiesto.json').exists())

    def test_otro_error_de_red_sigue_siendo_incompleto(self):
        import urllib.error
        caida = urllib.error.URLError(ConnectionResetError('reset'))
        with tempfile.TemporaryDirectory() as tmp, patch('scripts.captura_depositos.obtener', side_effect=caida), patch('scripts.captura_depositos.time.sleep'):
            self.assertFalse(capturar(Path(tmp) / 'captura', 'dentist_depot'))


if __name__ == '__main__':
    unittest.main()
