import tempfile
import unittest
from pathlib import Path

from scripts import sanear_bronce_historico as sanear


class SanearBronce(unittest.TestCase):
    def test_redacta_mailto_tel_y_correo(self):
        texto = '<a href="mailto:a@example.invalid">a@example.invalid</a> <a href="tel:+521234">x</a>'
        limpio, n = sanear.redactar(texto)
        self.assertNotIn('@', limpio)
        self.assertNotIn('tel:', limpio)
        self.assertEqual(n, 3)

    def test_dry_run_no_modifica_y_aplicar_si(self):
        with tempfile.TemporaryDirectory() as t:
            ruta = Path(t) / 'fuente' / 'lote' / 'a.html'
            ruta.parent.mkdir(parents=True)
            ruta.write_text('<a href="mailto:a@example.invalid">c</a>', encoding='utf-8')
            (ruta.parent / 'b.html').write_text('<p>limpio</p>', encoding='utf-8')
            seco = sanear.recorrer(t)
            self.assertEqual((seco['archivos_con_contacto'], seco['archivos_revisados']), (1, 2))
            self.assertEqual(seco['por_fuente'], {'fuente': 1})
            self.assertIn('mailto:', ruta.read_text(encoding='utf-8'))
            sanear.recorrer(t, aplicar=True)
            self.assertNotIn('mailto:', ruta.read_text(encoding='utf-8'))
            self.assertEqual(sanear.recorrer(t)['archivos_con_contacto'], 0)


if __name__ == '__main__':
    unittest.main()
