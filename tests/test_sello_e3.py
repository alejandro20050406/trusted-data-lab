"""Pruebas de los scripts E3 de análisis, escaneo de secretos y medición del Sello TDL."""
import json
import math
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import pandas as pd

from scripts import analisis_multivariado_e3 as am
from scripts import escanear_secretos as es
from scripts import medir_sello_tdl as ms
from scripts import verificar_reproducibilidad as vr

RAIZ = Path(__file__).resolve().parents[1]


class ScriptAnalisis(unittest.TestCase):
    def test_principal_escribe_todas_las_salidas_y_coinciden_con_las_versionadas(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            with mock.patch.object(am, 'SALIDA', tmp / 'multivariado'), \
                    mock.patch.object(am, 'DOCUMENTO', tmp / 'analisis.md'), \
                    mock.patch.object(am, 'TABLERO', tmp / 'mapa.json'), \
                    mock.patch('builtins.print'):
                am.principal([])
            for nombre in ('matriz_multivariada.csv', 'correlaciones.csv', 'pca_cargas.csv', 'resultados.json',
                           'mapa_componentes.png', 'biplot.png', 'qq_mahalanobis.png', 'sedimentacion.png'):
                self.assertTrue((tmp / 'multivariado' / nombre).exists(), nombre)
            documento = (tmp / 'analisis.md').read_text(encoding='utf-8')
            self.assertIn('Lambda de Wilks', documento)
            self.assertIn('Traza de Pillai', documento)
            # Las cifras versionadas son las que produce el script hoy. Se comparan con tolerancia
            # porque el álgebra lineal puede variar en el último decimal entre Windows y Linux.
            def cargar(ruta):
                return json.loads(Path(ruta).read_text(encoding='utf-8'))

            versionado = RAIZ / 'docs/E3/multivariado'
            iguales_con_tolerancia(self, cargar(tmp / 'multivariado/resultados.json'),
                                   cargar(versionado / 'resultados.json'), rel=1e-9, abs_=1e-9)
            for nombre in ('correlaciones.csv', 'pca_cargas.csv', 'matriz_multivariada.csv'):
                pd.testing.assert_frame_equal(pd.read_csv(tmp / 'multivariado' / nombre),
                                              pd.read_csv(versionado / nombre), check_exact=False, atol=2e-6)
            # El JSON del tablero redondea a 3 decimales: tolera un paso de redondeo.
            iguales_con_tolerancia(self, cargar(tmp / 'mapa.json'),
                                   cargar(RAIZ / 'consultorio/lib/observatorio/mapa-pca.json'), rel=0, abs_=1.5e-3)


def iguales_con_tolerancia(prueba, a, b, rel, abs_, ruta='$'):
    """Compara estructuras JSON: textos y enteros exactos, flotantes con tolerancia."""
    if isinstance(a, dict):
        prueba.assertEqual(set(a), set(b), ruta)
        for k in a:
            iguales_con_tolerancia(prueba, a[k], b[k], rel, abs_, f'{ruta}.{k}')
    elif isinstance(a, list):
        prueba.assertEqual(len(a), len(b), ruta)
        for i, (x, y) in enumerate(zip(a, b)):
            iguales_con_tolerancia(prueba, x, y, rel, abs_, f'{ruta}[{i}]')
    elif isinstance(a, float) or isinstance(b, float):
        prueba.assertTrue(math.isclose(a, b, rel_tol=rel, abs_tol=abs_), f'{ruta}: {a} != {b}')
    else:
        prueba.assertEqual(a, b, ruta)


def _repo_con(archivos):
    tmp = tempfile.TemporaryDirectory()
    raiz = Path(tmp.name)
    subprocess.run(['git', 'init', '-q'], cwd=raiz, check=True)
    for ruta, contenido in archivos.items():
        (raiz / ruta).parent.mkdir(parents=True, exist_ok=True)
        (raiz / ruta).write_text(contenido, encoding='utf-8')
    subprocess.run(['git', 'add', '-A'], cwd=raiz, check=True)
    subprocess.run(['git', '-c', 'user.name=prueba', '-c', 'user.email=prueba@ejemplo.test', 'commit', '-qm', 'x'],
                   cwd=raiz, check=True)
    return tmp, raiz


class EscanerSecretos(unittest.TestCase):
    # Los valores se arman en tiempo de ejecución para que este archivo no contenga ninguno.
    CLAVE_AWS = 'AKIA' + 'Q7XK2M9P4R8T1V6W'
    TOKEN_GH = 'ghp_' + 'a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8'

    def test_fecha_del_escaneo_solo_se_clasifica_en_la_evidencia_generada(self):
        fecha = b'2026-11-30'
        linea = b'  "fecha_secretos": "' + fecha + b'",'
        self.assertEqual(es.clasificar((es.EVIDENCIA_SELLO,), fecha, linea), 'fecha_de_escaneo')
        self.assertEqual(es.clasificar(('config.json',), fecha, linea), 'secreto_expuesto')
        self.assertEqual(es.clasificar((es.EVIDENCIA_SELLO, 'config.json'), fecha, linea),
                         'secreto_expuesto')

    def test_detecta_clasifica_y_no_guarda_el_valor(self):
        tmp, raiz = _repo_con({
            'config.py': f'clave = "{self.CLAVE_AWS}"\n',
            'tests/conf.ts': 'const PASSWORD = "clave-e2e-solo-pruebas-123";\n',
            'datos/bronce/pagina.html': f'<script>var t="{self.TOKEN_GH}"</script>',
            '.env': 'X=1\n',
            '.env.example': 'X=\n',
        })
        with tmp, mock.patch.object(es, 'RAIZ', raiz):
            r = es.escanear()
        texto = json.dumps(r)
        self.assertNotIn(self.CLAVE_AWS, texto)
        self.assertNotIn(self.TOKEN_GH, texto)
        clases = {(h['regla'], h['archivo']): h['clasificacion'] for h in r['hallazgos']}
        self.assertEqual(clases[('aws_access_key', 'config.py')], 'secreto_expuesto')
        self.assertEqual(clases[('asignacion_generica', 'tests/conf.ts')], 'valor_de_prueba_declarado')
        self.assertEqual(clases[('github_token', 'datos/bronce/pagina.html')], 'contenido_de_terceros_capturado')
        self.assertEqual(clases[('archivo_env_versionado', '.env')], 'secreto_expuesto')
        self.assertNotIn(('archivo_env_versionado', '.env.example'), clases)
        self.assertEqual(r['secretos_expuestos'], 2)
        self.assertTrue(all(h.get('primer_commit') for h in r['hallazgos']
                            if h['clasificacion'] != 'contenido_de_terceros_capturado'))

    def test_repositorio_limpio_devuelve_cero_y_codigo_cero(self):
        tmp, raiz = _repo_con({'a.py': 'x = 1\n'})
        with tmp, tempfile.TemporaryDirectory() as salida, mock.patch.object(es, 'RAIZ', raiz), \
                mock.patch('builtins.print'):
            codigo = es.principal(['--salida', str(Path(salida) / 's.json')])
            guardado = json.loads((Path(salida) / 's.json').read_text(encoding='utf-8'))
        self.assertEqual(codigo, 0)
        self.assertEqual(guardado['secretos_expuestos'], 0)

    def test_marca_de_prueba_es_palabra_completa_y_yaml_sin_comillas(self):
        clave = 'AKIA' + 'Z9Y8X7W6V5U4T3S2'
        tmp, raiz = _repo_con({
            'src/conf.py': f'# usar la version latest\nKEY = "{clave}"  # latest\n',
            'ci.yml': 'env:\n  DB_PASSWORD: ' + 'Sup3r' + 'Secreto9\n',
            'src/tipos.ts': 'password: z.string().min(12),\n',
            # Valores vacíos: la regla no debe tomar la variable de la línea siguiente como valor.
            'app/.env.example': 'SEED_PASSWORD=\nSEED_DENTISTA_NOMBRE=\nR2_SECRET_ACCESS_KEY=\nR2_BUCKET=\n',
        })
        with tmp, mock.patch.object(es, 'RAIZ', raiz):
            r = es.escanear()
        clases = {(h['regla'], h['archivo']): h['clasificacion'] for h in r['hallazgos']}
        self.assertEqual(clases[('aws_access_key', 'src/conf.py')], 'secreto_expuesto')
        self.assertEqual(clases[('asignacion_sin_comillas', 'ci.yml')], 'secreto_expuesto')
        self.assertNotIn(('asignacion_sin_comillas', 'src/tipos.ts'), clases)
        self.assertFalse([h for h in r['hallazgos'] if h['archivo'] == 'app/.env.example'])

    def test_blob_compartido_cuenta_todas_sus_rutas(self):
        clave = 'AKIA' + 'M1N2B3V4C5X6Z7L8'
        tmp, raiz = _repo_con({'datos/bronce/a.html': clave, 'src/copia.txt': clave})
        with tmp, mock.patch.object(es, 'RAIZ', raiz):
            r = es.escanear()
        self.assertEqual(r['secretos_expuestos'], 1)

    def test_url_con_credenciales(self):
        url = 'postgresql://usuario:' + 'Zq81mPx0aa' + '@ep-x.neon.tech/db'
        self.assertTrue(es.REGLAS['url_con_credenciales'].search(url.encode()))


def _ejecucion(i, creada, conclusion='success', evento='schedule'):
    return {'id': i, 'event': evento, 'status': 'completed', 'conclusion': conclusion, 'created_at': creada}


class MedicionSello(unittest.TestCase):
    def test_disponibilidad_asigna_dia_programado_y_cuenta_faltantes(self):
        registro = {'consultado_utc': '2026-11-30T21:00:00+00:00', 'ejecuciones': [
            _ejecucion(1, '2026-11-29T20:43:01Z'),
            _ejecucion(2, '2026-11-24T00:06:09Z'),            # programada el 23, iniciada tarde
            _ejecucion(3, '2026-11-19T20:50:15Z', 'failure'),
            _ejecucion(4, '2026-11-18T18:00:00Z', evento='workflow_dispatch'),
            _ejecucion(5, '2026-11-30T20:00:00Z'),            # día de la consulta: fuera de la ventana
        ]}
        d = ms.disponibilidad(registro)
        self.assertEqual((d['desde'], d['hasta']), ('2026-11-16', '2026-11-29'))
        dias = {f['dia_programado']: f for f in d['detalle']}
        self.assertTrue(dias['2026-11-23']['exitoso'])
        self.assertFalse(dias['2026-11-19']['exitoso'])
        self.assertFalse(dias['2026-11-18']['exitoso'])   # la manual no cuenta
        self.assertEqual(d['exitosas'], 2)
        self.assertAlmostEqual(d['proporcion'], 2 / 14)

    def test_completitud_no_exige_precio_en_issste(self):
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / 'oro.csv'
            comunes = 'identificador,fuente,producto,categoria,fecha_utc,sha256,archivo_bronce,registro_origen'
            ruta.write_text(
                f'tipo_registro,{comunes},estado_vinculo_issste,precio_observado_mxn,url,clave_issste_verificada,unidad,nivel_atencion\n'
                'oferta_comercial,u,f,p,c,2026,a,b,r,sin_correspondencia,10,https://x,,,\n'
                'catalogo_issste,k,ISSSTE,p,c,2026,a,b,r,registro_issste,,https://y,123,pieza,1er\n'
                'oferta_comercial,v,f,p,c,2026,a,b,r,sin_correspondencia,,https://z,,,\n',
                encoding='utf-8')
            c = ms.completitud(ruta)
        self.assertEqual(c['filas_completas'], 2)
        self.assertEqual(c['celdas_evaluadas'], 12 * 2 + 13)
        self.assertEqual(c['celdas_evaluadas'] - c['celdas_no_vacias'], 1)

    def test_completitud_del_dataset_publicado_es_alta(self):
        self.assertGreaterEqual(ms.completitud()['proporcion_celdas'], 0.95)

    def test_documento_declara_no_cumple_cuando_falta_un_criterio(self):
        registro = {'consultado_utc': '2026-11-30T21:00:00+00:00',
                    'ejecuciones': [_ejecucion(i, f'2026-11-{d:02d}T20:00:00Z') for i, d in enumerate(range(16, 30))]}
        with tempfile.TemporaryDirectory() as tmp:
            evidencia = Path(tmp)
            (evidencia / 'ejecuciones_captura.json').write_text(json.dumps(registro), encoding='utf-8')
            (evidencia / 'cobertura.json').write_text(json.dumps({
                'meta': {'version': '7', 'timestamp': '2026-11-30T00:00:00'},
                'totals': {'percent_covered': 70.0, 'covered_lines': 7, 'num_statements': 10}}), encoding='utf-8')
            with mock.patch.object(ms, 'EVIDENCIA', evidencia), \
                    mock.patch.object(ms, 'DOCUMENTO', evidencia / 'sello.md'), mock.patch('builtins.print'):
                ms.principal(['--sin-red'])
            texto = (evidencia / 'sello.md').read_text(encoding='utf-8')
            resumen = json.loads((evidencia / 'sello.json').read_text(encoding='utf-8'))
        self.assertEqual(resumen['disponibilidad']['exitosas'], 14)
        self.assertIn('No se solicita el sello como concedido', texto)
        self.assertIn('No verificable', texto)   # auditoría, secretos y reproducibilidad sin medición
        self.assertIn('| Disponibilidad medida de la captura | 95 % en los últimos 14 días | 14 de 14', texto)


class Desactualizacion(unittest.TestCase):
    def test_cambios_desde_ignora_la_evidencia_y_detecta_codigo(self):
        tmp, raiz = _repo_con({'src/a.py': 'x = 1\n', 'docs/E3/calidad/evidencia/s.json': '{}\n'})
        with tmp, mock.patch.object(ms, 'RAIZ', raiz):
            commit = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=raiz, capture_output=True, text=True).stdout.strip()
            (raiz / 'docs/E3/calidad/evidencia/s.json').write_text('{"a": 1}\n')
            self.assertEqual(ms.cambios_desde(commit), [])
            (raiz / 'src/a.py').write_text('x = 2\n')
            self.assertEqual(ms.cambios_desde(commit), ['src/a.py'])
            self.assertTrue(ms.cambios_desde('0' * 40)[0].startswith('commit'))


class Reproducibilidad(unittest.TestCase):
    def test_comparar_detecta_diferencias_y_faltantes(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            (Path(a) / 'x.csv').write_text('1')
            (Path(b) / 'x.csv').write_text('1')
            (Path(a) / 'y.csv').write_text('1')
            (Path(b) / 'y.csv').write_text('2')
            (Path(a) / 'z.csv').write_text('1')
            filas = {f['archivo']: f['igual'] for f in vr.comparar(a, b, ['x.csv', 'y.csv', 'z.csv'])}
        self.assertEqual(filas, {'x.csv': True, 'y.csv': False, 'z.csv': False})

    def test_datapackage_que_solo_cambia_la_fecha_no_es_diferencia_real(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            (Path(a) / 'datapackage.json').write_text('{"name": "x", "created": "2026-11-29T00:00:00+00:00"}')
            (Path(b) / 'datapackage.json').write_text('{"name": "x", "created": "2026-11-30T00:00:00+00:00"}')
            (Path(a) / 'SHA256SUMS.txt').write_text('aa  oro.csv\nbb  datapackage.json\n')
            (Path(b) / 'SHA256SUMS.txt').write_text('aa  oro.csv\ncc  datapackage.json\n')
            filas = vr.comparar(a, b, ['datapackage.json', 'SHA256SUMS.txt'])
        self.assertTrue(all(not f['igual'] and f['igual_sin_fecha_de_publicacion'] for f in filas))

    def test_limpiar_quita_rutas_temporales_y_de_usuario(self):
        texto = r'en C:\Users\alguien\AppData\Local\Temp\tdl-repro-ab12\venv y C:/Users/otra/x'
        self.assertEqual(vr.limpiar(texto), r'en <temporal>\venv y <usuario>/x')


class Retrospectiva(unittest.TestCase):
    def test_lee_fechas_iso_y_escritas(self):
        from scripts.retrospectiva_psp import etapa, leer_fecha
        self.assertEqual(leer_fecha('2026-11-25')[1], 'iso')
        fecha, formato = leer_fecha('12 de noviembre 2026')
        self.assertEqual((fecha.isoformat(), formato), ('2026-11-12', 'texto'))
        self.assertEqual(leer_fecha('11 de noviembre')[0].isoformat(), '2026-11-11')
        self.assertIsNone(leer_fecha('ayer')[0])
        self.assertEqual([etapa(leer_fecha(f)[0]) for f in ('2026-11-06', '2026-11-13', '2026-11-14', '2026-11-30')],
                         ['E0', 'E1', 'E2', 'E3'])


if __name__ == '__main__':
    unittest.main()
