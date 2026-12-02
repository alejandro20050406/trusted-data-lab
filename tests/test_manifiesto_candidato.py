import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.manifiesto_candidato import huella, main, manifiesto


class ManifiestoCandidatoTest(unittest.TestCase):
    def test_enlaza_archivos_codigo_y_ejecucion(self):
        with tempfile.TemporaryDirectory() as carpeta:
            raiz = Path(carpeta)
            oro = raiz / 'oro.csv'
            oro.write_text('precio\n120\n', encoding='utf-8')
            tablero = raiz / 'mapa-pca.json'
            tablero.write_text(json.dumps({
                'sha256_entrada': huella(oro), 'fecha_corte_datos': '2026-12-02', 'n_unidades': 1,
            }), encoding='utf-8')
            with patch('scripts.manifiesto_candidato.os.environ', {
                'GITHUB_SHA': 'otro', 'GITHUB_SHA_CANDIDATO': 'corte', 'CAPTURA_ID': '21', 'CAPTURA_INTENTO': '2',
            }), patch('sys.argv', ['manifiesto_candidato', str(tablero), str(oro)]):
                main()
            datos = json.loads((raiz / 'manifiesto.json').read_text(encoding='utf-8'))
            self.assertEqual(datos['fecha_generacion_utc'][-6:], '+00:00')
            self.assertEqual((datos['corte_utc'], datos['unidades']), ('2026-12-02', 1))
            self.assertEqual((datos['sha_codigo'], datos['captura_id'], datos['captura_intento']), ('corte', '21', '2'))
            self.assertEqual((datos['sha256_oro'], datos['sha256_tablero']), (huella(oro), huella(tablero)))
            oro.write_text('precio\n121\n', encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'no coincide'):
                manifiesto(tablero, oro)
