import json
import tempfile
import unittest
from pathlib import Path

from scripts import verificar_reproducibilidad as repro


class Comparacion(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.a = Path(self.tmp.name) / 'a'
        self.b = Path(self.tmp.name) / 'b'
        self.a.mkdir()
        self.b.mkdir()

    def test_archivos_iguales_diferentes_y_ausentes(self):
        (self.a / 'x.csv').write_text('1', encoding='utf-8')
        (self.b / 'x.csv').write_text('1', encoding='utf-8')
        (self.a / 'y.csv').write_text('1', encoding='utf-8')
        (self.b / 'y.csv').write_text('2', encoding='utf-8')
        (self.a / 'z.csv').write_text('1', encoding='utf-8')
        filas = {f['archivo']: f for f in repro.comparar(self.a, self.b, ['x.csv', 'y.csv', 'z.csv'])}
        self.assertTrue(filas['x.csv']['igual'])
        self.assertFalse(filas['y.csv']['igual'])
        self.assertNotIn('igual_sin_fecha_de_publicacion', filas['y.csv'])
        self.assertFalse(filas['z.csv']['igual'])
        self.assertIsNone(filas['z.csv']['sha256_reproducido'])

    def test_datapackage_ignora_solo_created(self):
        (self.a / 'datapackage.json').write_text(json.dumps({'created': '1', 'n': 3}), encoding='utf-8')
        (self.b / 'datapackage.json').write_text(json.dumps({'created': '2', 'n': 3}), encoding='utf-8')
        fila = repro.comparar(self.a, self.b, ['datapackage.json'])[0]
        self.assertFalse(fila['igual'])
        self.assertTrue(fila['igual_sin_fecha_de_publicacion'])

    def test_datapackage_con_diferencia_real_no_se_excusa(self):
        (self.a / 'datapackage.json').write_text(json.dumps({'created': '1', 'n': 3}), encoding='utf-8')
        (self.b / 'datapackage.json').write_text(json.dumps({'created': '2', 'n': 4}), encoding='utf-8')
        fila = repro.comparar(self.a, self.b, ['datapackage.json'])[0]
        self.assertFalse(fila['igual_sin_fecha_de_publicacion'])

    def test_sumas_ignora_la_linea_de_datapackage(self):
        (self.a / 'SHA256SUMS.txt').write_text('aa  datapackage.json\nbb  x.csv\n', encoding='utf-8')
        (self.b / 'SHA256SUMS.txt').write_text('cc  datapackage.json\nbb  x.csv\n', encoding='utf-8')
        fila = repro.comparar(self.a, self.b, ['SHA256SUMS.txt'])[0]
        self.assertTrue(fila['igual_sin_fecha_de_publicacion'])

    def test_otros_archivos_no_tienen_excepcion(self):
        self.assertIsNone(repro._sin_marca_de_tiempo('x.csv', self.a))


class Limpieza(unittest.TestCase):
    def test_oculta_usuario_y_carpeta_temporal(self):
        texto = r'C:\Users\persona\AppData\Local\Temp\tdl-repro-ab12\repo falló'
        limpio = repro.limpiar(texto)
        self.assertNotIn('persona', limpio)
        self.assertNotIn('tdl-repro-ab12', limpio)

    def test_ruta_git_bash(self):
        self.assertIn('<usuario>', repro.limpiar('/c/Users/persona/x'))


if __name__ == '__main__':
    unittest.main()
