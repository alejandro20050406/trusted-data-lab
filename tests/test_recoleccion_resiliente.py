import datetime as dt
import json
import tempfile
import unittest
from pathlib import Path

from scripts.captura_dental import AccesoRechazado, RedInalcanzable
from scripts.recoleccion_resiliente import recolectar


class RecoleccionResilienteTests(unittest.TestCase):
    def test_recupera_fallo_transitorio_sin_publicar_intento_parcial(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            llamadas = []

            def fuente(destino):
                destino.mkdir(parents=True)
                llamadas.append(destino)
                (destino / 'manifiesto.json').write_text('completa' if len(llamadas) == 2 else 'parcial')
                return len(llamadas) == 2

            pausas = []
            self.assertTrue(recolectar({'dental': (fuente, root / 'bronce')}, root / 'intentos',
                                      esperas=(1,), dormir=pausas.append))
            publicados = list((root / 'bronce').glob('*/manifiesto.json'))
            self.assertEqual([p.read_text() for p in publicados], ['completa'])
            self.assertEqual(len(list((root / 'intentos').glob('**/manifiesto.json'))), 2)
            self.assertEqual(pausas, [1])
            bitacora, = (root / 'intentos').glob('*/bitacora.jsonl')
            intentos = [json.loads(linea) for linea in bitacora.read_text(encoding='utf-8').splitlines()]
            self.assertEqual([i['intento'] for i in intentos], [1, 2])
            self.assertEqual([i['estado'] for i in intentos], ['incompleta', 'completa'])
            for intento in intentos:
                self.assertEqual(intento['fuente'], 'dental')
                self.assertGreaterEqual(intento['duracion_segundos'], 0)
                self.assertLessEqual(dt.datetime.fromisoformat(intento['inicio_utc']),
                                     dt.datetime.fromisoformat(intento['fin_utc']))

    def test_agotamiento_falla_y_no_publica_datos_parciales(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            def fuente(destino):
                destino.mkdir(parents=True)
                (destino / 'manifiesto.json').write_text('parcial')
                return False
            self.assertFalse(recolectar({'dental': (fuente, root / 'bronce')}, root / 'intentos',
                                       esperas=(1,), dormir=lambda _: None))
            self.assertFalse((root / 'bronce').exists())

    def test_no_repite_fuente_que_ya_se_recupero(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            llamadas = {'buena': 0, 'mala': 0}
            def fuente(nombre):
                def ejecutar(destino):
                    destino.mkdir(parents=True)
                    llamadas[nombre] += 1
                    return nombre == 'buena'
                return ejecutar
            self.assertFalse(recolectar({n: (fuente(n), root / n) for n in llamadas}, root / 'intentos',
                                       esperas=(1, 2), dormir=lambda _: None))
            self.assertEqual(llamadas, {'buena': 1, 'mala': 3})

    def test_rechazo_del_sitio_no_se_reintenta_ni_espera(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            llamadas = {'buena': 0, 'rechazada': 0}
            def fuente(nombre):
                def ejecutar(destino):
                    destino.mkdir(parents=True)
                    llamadas[nombre] += 1
                    if nombre == 'rechazada':
                        raise AccesoRechazado('https://ejemplo.test respondió HTTP 403')
                    return True
                return ejecutar
            pausas = []
            self.assertFalse(recolectar({n: (fuente(n), root / n) for n in llamadas}, root / 'intentos',
                                       esperas=(60, 300, 900), dormir=pausas.append))
            self.assertEqual(llamadas, {'buena': 1, 'rechazada': 1})
            self.assertEqual(pausas, [])
            self.assertFalse((root / 'rechazada').exists())
            bitacora, = (root / 'intentos').glob('*/bitacora.jsonl')
            registros = {r['fuente']: r for r in map(json.loads, bitacora.read_text(encoding='utf-8').splitlines())}
            self.assertEqual(registros['rechazada']['estado'], 'rechazada')
            self.assertIn('HTTP 403', registros['rechazada']['detalle'])
            self.assertEqual(registros['buena']['estado'], 'completa')

    def test_rechazo_no_interrumpe_reintentos_de_otras_fuentes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            llamadas = {'transitoria': 0, 'rechazada': 0}
            def fuente(nombre):
                def ejecutar(destino):
                    destino.mkdir(parents=True)
                    llamadas[nombre] += 1
                    if nombre == 'rechazada':
                        raise AccesoRechazado('HTTP 403')
                    return llamadas[nombre] == 2
                return ejecutar
            pausas = []
            self.assertFalse(recolectar({n: (fuente(n), root / n) for n in llamadas}, root / 'intentos',
                                       esperas=(1, 2), dormir=pausas.append))
            self.assertEqual(llamadas, {'transitoria': 2, 'rechazada': 1})
            self.assertEqual(pausas, [1])


    def test_fuente_opcional_rechazada_no_detiene_la_captura(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            def buena(destino):
                destino.mkdir(parents=True)
                return True
            def rechazada(destino):
                destino.mkdir(parents=True)
                raise AccesoRechazado('HTTP 403')
            pausas = []
            self.assertTrue(recolectar({'buena': (buena, root / 'bronce'), 'imdent': (rechazada, root / 'imd')},
                                       root / 'intentos', esperas=(60,), dormir=pausas.append,
                                       opcionales={'imdent'}))
            self.assertEqual(pausas, [])
            self.assertFalse((root / 'imd').exists())
            bitacora, = (root / 'intentos').glob('*/bitacora.jsonl')
            registros = {r['fuente']: r for r in map(json.loads, bitacora.read_text(encoding='utf-8').splitlines())}
            self.assertEqual(registros['imdent']['estado'], 'rechazada')
            self.assertTrue(registros['imdent']['opcional'])
            self.assertNotIn('opcional', registros['buena'])

    def test_fuente_opcional_incompleta_se_reintenta_y_no_detiene_la_captura(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            llamadas = []
            def incompleta(destino):
                destino.mkdir(parents=True)
                llamadas.append(destino)
                return False
            self.assertTrue(recolectar({'imdent': (incompleta, root / 'imd')}, root / 'intentos',
                                       esperas=(1, 2), dormir=lambda _: None, opcionales={'imdent'}))
            self.assertEqual(len(llamadas), 3)

    def test_fuente_obligatoria_rechazada_sigue_deteniendo_la_captura(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            def rechazada(destino):
                destino.mkdir(parents=True)
                raise AccesoRechazado('HTTP 403')
            self.assertFalse(recolectar({'dental': (rechazada, root / 'bronce')}, root / 'intentos',
                                        esperas=(1,), dormir=lambda _: None, opcionales={'imdent'}))


    def test_fuente_sin_red_no_se_reintenta_y_detiene_la_captura(self):
        with tempfile.TemporaryDirectory() as carpeta:
            root = Path(carpeta)
            llamadas = []
            esperas = []

            def sin_red(destino):
                llamadas.append(destino)
                destino.mkdir(parents=True)
                raise RedInalcanzable('dentist_depot sin ruta de red (Errno 101)')
            self.assertFalse(recolectar({'dentist_depot': (sin_red, root / 'bronce')}, root / 'intentos',
                                        esperas=(60, 300, 900), dormir=esperas.append))
            self.assertEqual(len(llamadas), 1)
            self.assertEqual(esperas, [])
            bitacora = next((root / 'intentos').glob('*/bitacora.jsonl'))
            registro = json.loads(bitacora.read_text(encoding='utf-8').splitlines()[0])
            self.assertEqual(registro['estado'], 'sin_red')
            self.assertIn('Errno 101', registro['detalle'])

class FichasDentalesOpcionalesTest(unittest.TestCase):
    def test_imdent_y_dentalink_son_opcionales_y_tu_universo_no(self):
        from scripts.recoleccion_resiliente import FICHAS_DENTALES_OPCIONALES
        self.assertIn('imdent', FICHAS_DENTALES_OPCIONALES)
        self.assertIn('dentalink_market', FICHAS_DENTALES_OPCIONALES)
        self.assertNotIn('tu_universo_dental', FICHAS_DENTALES_OPCIONALES)


if __name__ == '__main__':
    unittest.main()
