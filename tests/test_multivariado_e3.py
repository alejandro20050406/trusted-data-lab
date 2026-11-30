"""Pruebas del análisis multivariado E3.

Las funciones estadísticas se verifican contra valores publicados para el conjunto iris
(Fisher, 1936), incluido en tests/datos/iris.csv:
- Mardia en Iris setosa: asimetría 25.6643 (p = 0.1772) y curtosis 1.2950 (p = 0.1953),
  salida del paquete MVN de R (Korkmaz, Goksuluk y Zararsiz, 2014) en su manual.
- M de Box por especie: chi-cuadrada 140.943 con 20 gl, salida de biotools::boxM en R.
- MANOVA por especie: lambda de Wilks 0.02344 y traza de Pillai 1.19190.
"""
import json
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from src import multivariado_e3 as mv

RAIZ = Path(__file__).resolve().parents[1]
IRIS = pd.read_csv(RAIZ / 'tests' / 'datos' / 'iris.csv')
MEDIDAS = ['largo_sepalo', 'ancho_sepalo', 'largo_petalo', 'ancho_petalo']


def oro_ficticio():
    filas = []
    for tienda, base in (('deposito-dental-q-narvarte', 100), ('ddc-deposito-dental-del-caribe', 1000),
                         ('deposito-dental-goldentist', 5000)):
        for i in range(12):
            filas.append({'tipo_registro': 'oferta_comercial', 'fuente': 'imdent_catalogo',
                          'tienda_imdent': tienda, 'identificador': f'https://x/{tienda}/{i}',
                          'producto': f'Resina A{i} {"4 g" if i % 2 else ""}',
                          'categoria': 'resinas' if i % 3 else 'guantes',
                          'precio_observado_mxn': str(base + 10 * i)})
    filas.append({'tipo_registro': 'catalogo_issste', 'fuente': 'ISSSTE', 'tienda_imdent': '',
                  'identificador': '1|1er', 'producto': 'Gasa', 'categoria': 'gasas',
                  'precio_observado_mxn': ''})
    filas.append({'tipo_registro': 'oferta_comercial', 'fuente': 'dentalink_market', 'tienda_imdent': '',
                  'identificador': 'https://d/1', 'producto': 'Resina', 'categoria': 'resinas',
                  'precio_observado_mxn': '1199'})
    return pd.DataFrame(filas)


class ReferenciasPublicadas(unittest.TestCase):
    def test_mardia_iris_setosa_coincide_con_mvn(self):
        r = mv.mardia(IRIS.loc[IRIS.especie == 'setosa', MEDIDAS].to_numpy())
        self.assertAlmostEqual(r['asimetria_estadistico'], 25.6643445196, places=6)
        self.assertAlmostEqual(r['asimetria_p'], 0.1771858845, places=6)
        self.assertAlmostEqual(r['curtosis_z'], 1.2949922371, places=6)
        self.assertAlmostEqual(r['curtosis_p'], 0.1953229074, places=6)
        self.assertEqual(r['asimetria_gl'], 20)

    def test_mardia_muestra_pequena_aplica_correccion(self):
        x = IRIS.loc[IRIS.especie == 'setosa', MEDIDAS].to_numpy()[:15]
        r = mv.mardia(x)
        sin_correccion = r['n'] * r['b1p'] / 6
        self.assertGreater(r['asimetria_estadistico'], sin_correccion)

    def test_box_m_iris_coincide_con_biotools(self):
        r = mv.box_m(IRIS[MEDIDAS].to_numpy(), IRIS.especie)
        self.assertAlmostEqual(r['M'], 146.6632, places=3)
        self.assertAlmostEqual(r['chi2'], 140.9430, places=3)
        self.assertEqual(r['gl'], 20)
        self.assertLess(r['p'], 1e-15)

    def test_box_m_con_grupo_singular_no_inventa_estadistico(self):
        x = IRIS[MEDIDAS].to_numpy().copy()
        x[IRIS.especie == 'setosa', 3] = 0.2
        self.assertIsNone(mv.box_m(x, IRIS.especie)['M'])

    def test_manova_iris_wilks_y_pillai(self):
        r = mv.manova(IRIS.rename(columns={'especie': 'grupo'}), MEDIDAS)
        self.assertAlmostEqual(r['wilks']['valor'], 0.023439, places=5)
        self.assertAlmostEqual(r['pillai']['valor'], 1.191899, places=5)
        self.assertEqual((r['pillai']['gl_num'], r['pillai']['gl_den']), (8, 290))

    def test_pillai_directo_coincide_con_statsmodels(self):
        directo = mv.traza_pillai(IRIS[MEDIDAS].to_numpy(), IRIS.especie)
        self.assertAlmostEqual(directo, 1.191899, places=5)

    def test_permutacion_detecta_grupos_distintos_y_es_reproducible(self):
        x, g = IRIS[MEDIDAS].to_numpy(), IRIS.especie.to_numpy()
        a = mv.pillai_permutacion(x, g, permutaciones=99)
        b = mv.pillai_permutacion(x, g, permutaciones=99)
        self.assertEqual(a, b)
        self.assertAlmostEqual(a['p'], 0.01)

    def test_permutacion_sin_diferencia_no_rechaza(self):
        rng = np.random.default_rng(1)
        x = rng.normal(size=(120, 3))
        g = np.repeat(['a', 'b', 'c'], 40)
        self.assertGreater(mv.pillai_permutacion(x, g, permutaciones=199)['p'], 0.05)


class Pca(unittest.TestCase):
    def test_pca_estandariza_y_suma_varianza(self):
        x = IRIS[MEDIDAS].to_numpy() * np.array([1, 1000, 1, 1])
        r = mv.pca(x, MEDIDAS)
        self.assertAlmostEqual(r['varianza']['varianza_explicada'].sum(), 1.0)
        # Con estandarización, multiplicar una variable por 1000 no cambia el resultado.
        base = mv.pca(IRIS[MEDIDAS].to_numpy(), MEDIDAS)
        np.testing.assert_allclose(r['valores'], base['valores'])
        # Valor propio de iris estandarizado (matriz de correlaciones): 2.9185.
        self.assertAlmostEqual(r['valores'][0], 2.9185, places=3)

    def test_signo_de_componente_fijo(self):
        r = mv.pca(IRIS[MEDIDAS].to_numpy(), MEDIDAS)
        for c in r['cargas'].columns:
            columna = r['cargas'][c]
            self.assertGreater(columna[columna.abs().idxmax()], 0)

    def test_nombre_solo_si_las_cargas_lo_sustentan(self):
        cargas = pd.DataFrame({'CP1': [0.9, 0.2]}, index=['a', 'b'])
        self.assertTrue(mv.nombre_respaldado(cargas, 'CP1', ['a']))
        self.assertFalse(mv.nombre_respaldado(cargas, 'CP1', ['a', 'b']))


class Matriz(unittest.TestCase):
    def test_construir_matriz_variables_y_exclusiones(self):
        matriz, excluidas = mv.construir_matriz(oro_ficticio())
        self.assertEqual(len(matriz), 36)
        self.assertEqual(excluidas['catalogo_issste_sin_precio'], 1)
        self.assertEqual(excluidas['otras_fuentes_una_ficha'], 1)
        self.assertEqual(set(matriz.grupo), {'Q Narvarte', 'Del Caribe', 'Goldentist'})
        self.assertFalse(matriz[mv.VARIABLES].isna().any().any())
        fila = matriz[matriz.identificador == 'https://x/deposito-dental-q-narvarte/1'].iloc[0]
        self.assertAlmostEqual(fila.log_precio, np.log10(110))
        self.assertEqual(fila.palabras_nombre, 4)   # Resina A1 4 g
        self.assertEqual(fila.digitos_nombre, 2)
        self.assertAlmostEqual(fila.log_surtido, np.log10(8))  # 8 resinas en Q Narvarte

    def test_desviacion_de_categoria_centrada_en_cero(self):
        matriz, _ = mv.construir_matriz(oro_ficticio())
        for _, sub in matriz.groupby('categoria'):
            self.assertAlmostEqual(sub.desv_categoria.median(), 0.0)

    def test_excluye_precios_no_validos(self):
        oro = oro_ficticio()
        oro.loc[0, 'precio_observado_mxn'] = '0'
        oro.loc[1, 'precio_observado_mxn'] = ''
        _, excluidas = mv.construir_matriz(oro)
        self.assertEqual(excluidas['imdent_sin_precio_valido'], 2)

    def test_error_familia(self):
        self.assertAlmostEqual(mv.error_familia(5), 1 - 0.95 ** 5)


class SalidasPublicadas(unittest.TestCase):
    """Las cifras versionadas coinciden con lo que calcula hoy el módulo sobre el dataset publicado."""

    def test_resultados_versionados_coinciden(self):
        ruta = RAIZ / 'docs' / 'E3' / 'multivariado' / 'resultados.json'
        guardado = json.loads(ruta.read_text(encoding='utf-8'))
        oro = pd.read_csv(RAIZ / guardado['entrada'], dtype=str, keep_default_na=False, na_values=[''])
        matriz, _ = mv.construir_matriz(oro)
        self.assertEqual(len(matriz), guardado['n_unidades'])
        x = matriz[mv.VARIABLES].to_numpy()
        self.assertAlmostEqual(mv.mardia(x)['curtosis_z'], guardado['mardia']['curtosis_z'], places=6)
        manova = mv.manova(matriz, mv.VARIABLES)
        self.assertAlmostEqual(manova['pillai']['valor'], guardado['manova']['pillai']['valor'], places=8)

    def test_json_del_tablero_es_coherente(self):
        datos = json.loads((RAIZ / 'consultorio' / 'lib' / 'observatorio' / 'mapa-pca.json')
                           .read_text(encoding='utf-8'))
        self.assertEqual(len(datos['puntos']), datos['n_unidades'])
        self.assertEqual(sum(g['n'] for g in datos['grupos']), datos['n_unidades'])
        self.assertNotIn('sin nombre de negocio', [c['nombre'] for c in datos['componentes']])


if __name__ == '__main__':
    unittest.main()
