import hashlib
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch
from scripts.captura_dental import capturar, permitido, validar_html
from src.e1 import extraer_producto


class CapturaDentalTest(unittest.TestCase):
    def test_robots_deniega_ruta(self):
        self.assertFalse(permitido('User-agent: *\nDisallow: /privado', 'https://ejemplo.test/privado/x'))
        self.assertTrue(permitido('User-agent: *\nDisallow: /privado', 'https://ejemplo.test/producto'))

    def test_rechaza_pagina_sin_precio(self):
        with self.assertRaises(ValueError):
            validar_html(b'<html>servicio no disponible</html>')

    @patch('scripts.captura_dental.obtener')
    def test_captura_minimiza_antes_de_escribir_y_conserva_oferta(self, obtener):
        html = (b'<html>Precio $240.00 MXN<a href="mailto:privado@example.invalid">Soporte</a>'
                b'<script type="application/ld+json">{"@type":"Product","name":"Resina",'
                b'"offers":{"@type":"Offer","priceCurrency":"MXN","price":240},'
                b'"email":"privado@example.invalid"}</script></html>')
        obtener.side_effect = [
            (b'User-agent: *\nAllow: /', 'text/plain', 'https://ejemplo.test/robots.txt'),
            (html, 'text/html', 'https://ejemplo.test/producto'),
        ]
        fuentes = [{'id': 'ejemplo', 'url': 'https://ejemplo.test/producto'}]
        with tempfile.TemporaryDirectory() as carpeta:
            resultados = capturar(Path(carpeta), fuentes)
            self.assertEqual(resultados[0]['estado'], 'ok')
            ruta = Path(carpeta) / resultados[0]['archivo']
            datos = ruta.read_bytes()
            self.assertNotIn(b'privado@example.invalid', datos)
            self.assertEqual(extraer_producto(datos.decode()), extraer_producto(html.decode()))
            self.assertEqual(resultados[0]['sha256'], hashlib.sha256(datos).hexdigest())

    @patch('scripts.captura_dental.obtener')
    def test_no_descarga_producto_si_robots_lo_prohibe(self, obtener):
        obtener.return_value = (b'User-agent: *\nDisallow: /producto', 'text/plain', 'https://ejemplo.test/robots.txt')
        with tempfile.TemporaryDirectory() as carpeta:
            resultados = capturar(Path(carpeta), [{'id': 'ejemplo', 'url': 'https://ejemplo.test/producto'}])
            self.assertEqual(resultados[0]['estado'], 'error')
            self.assertEqual(obtener.call_count, 1)

    @patch('scripts.captura_dental.obtener')
    def test_registra_si_el_error_ocurre_en_robots(self, obtener):
        obtener.side_effect = urllib.error.URLError('fallo TLS')
        with tempfile.TemporaryDirectory() as carpeta:
            resultado = capturar(Path(carpeta), [{'id': 'ejemplo', 'url': 'https://ejemplo.test/producto'}])
            self.assertEqual(resultado[0]['etapa_error'], 'robots')

    @patch('scripts.captura_dental.obtener')
    def test_marca_rechazo_http_403(self, obtener):
        import io
        obtener.side_effect = urllib.error.HTTPError('https://ejemplo.test/robots.txt', 403, 'Forbidden', {}, io.BytesIO())
        with tempfile.TemporaryDirectory() as carpeta:
            resultado = capturar(Path(carpeta), [{'id': 'ejemplo', 'url': 'https://ejemplo.test/producto'}])
            self.assertEqual(resultado[0]['estado'], 'error')
            self.assertEqual(resultado[0]['rechazo_http'], 403)

    @patch('scripts.captura_dental.obtener')
    def test_marca_pagina_retirada_http_404(self, obtener):
        import io
        obtener.side_effect = [
            (b'User-agent: *\nAllow: /\n', 'text/plain', 'https://ejemplo.test/robots.txt'),
            urllib.error.HTTPError('https://ejemplo.test/producto', 404, 'Not Found', {}, io.BytesIO()),
        ]
        with tempfile.TemporaryDirectory() as carpeta:
            resultado = capturar(Path(carpeta), [{'id': 'ejemplo', 'url': 'https://ejemplo.test/producto'}])
            self.assertEqual(resultado[0]['estado'], 'error')
            self.assertEqual(resultado[0]['etapa_error'], 'producto')
            self.assertEqual(resultado[0]['pagina_retirada'], 404)
            self.assertNotIn('rechazo_http', resultado[0])

    @patch('scripts.captura_dental.obtener')
    def test_marca_red_inalcanzable_errno_101(self, obtener):
        import errno
        obtener.side_effect = urllib.error.URLError(OSError(errno.ENETUNREACH, 'Network is unreachable'))
        with tempfile.TemporaryDirectory() as carpeta:
            resultado = capturar(Path(carpeta), [{'id': 'ejemplo', 'url': 'https://ejemplo.test/producto'}])
            self.assertEqual(resultado[0]['estado'], 'error')
            self.assertTrue(resultado[0]['red_inalcanzable'])
            self.assertNotIn('rechazo_http', resultado[0])
