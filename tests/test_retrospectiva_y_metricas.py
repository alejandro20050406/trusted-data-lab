import datetime as dt
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd

from scripts import retrospectiva_psp as psp
from src import series_e1


class LeerFecha(unittest.TestCase):
    def test_iso(self):
        self.assertEqual(psp.leer_fecha('2026-11-25'), (dt.date(2026, 11, 25), 'iso'))

    def test_texto_con_y_sin_anio(self):
        self.assertEqual(psp.leer_fecha('12 de noviembre 2026'), (dt.date(2026, 11, 12), 'texto'))
        self.assertEqual(psp.leer_fecha('3 de noviembre'), (dt.date(2026, 11, 3), 'texto'))

    def test_ilegible_y_vacio(self):
        self.assertEqual(psp.leer_fecha('ayer'), (None, 'ilegible'))
        self.assertEqual(psp.leer_fecha(None), (None, 'ilegible'))
        self.assertEqual(psp.leer_fecha('4 de nada 2026'), (None, 'ilegible'))

    def test_etapa_posterior_a_la_ultima(self):
        self.assertEqual(psp.etapa(dt.date(2030, 1, 1)), 'posterior')
        self.assertNotEqual(psp.etapa(dt.date(2026, 11, 1)), 'posterior')

    def test_leer_csv_omite_filas_vacias_y_numera(self):
        with tempfile.TemporaryDirectory() as t:
            ruta = Path(t) / 'x.csv'
            ruta.write_text('﻿a,b\n1,2\n,\n3,4\n', encoding='utf-8')
            campos, filas = psp.leer_csv(ruta)
        self.assertEqual(campos, ['a', 'b'])
        self.assertEqual([n for n, _ in filas], [2, 4])


class AnalisisRegistros(unittest.TestCase):
    def test_analizar_y_narrativa_con_registros_reales(self):
        with mock.patch.object(psp, 'commits_por_autor_y_etapa', return_value={('Ángel', 'E3'): 2}):
            resultado = psp.analizar()
        self.assertEqual(set(resultado['columnas']), {'Adrián', 'Ángel'})
        self.assertTrue(resultado['tiempo'])
        texto = psp.narrativa(resultado)
        self.assertIn('**E3:**', texto)
        self.assertIn('**Lectura:**', texto)
        self.assertIn('2 commits', texto)


class SeriesBasicas(unittest.TestCase):
    def test_metricas(self):
        m = series_e1.metricas([10, 20], [12, 18])
        self.assertAlmostEqual(m['MAE'], 2.0)
        self.assertAlmostEqual(m['RMSE'], 2.0)
        self.assertAlmostEqual(m['MAPE'], (0.2 + 0.1) / 2 * 100)

    def test_separar_respeta_horizonte(self):
        serie = pd.Series(np.arange(30.0))
        entrenamiento, prueba = series_e1.separar(serie, 4)
        self.assertEqual((len(entrenamiento), len(prueba)), (26, 4))
        self.assertEqual(prueba.iloc[0], 26.0)

    def test_diferenciar_quita_observaciones(self):
        serie = pd.Series(np.arange(40.0) ** 2)
        self.assertEqual(len(series_e1.diferenciar(serie, 1, 0)), 39)
        self.assertEqual(len(series_e1.diferenciar(serie, 0, 1)), 40 - series_e1.PERIODO)
        self.assertTrue((series_e1.diferenciar(serie, 2, 0) == 2.0).all())


if __name__ == '__main__':
    unittest.main()
