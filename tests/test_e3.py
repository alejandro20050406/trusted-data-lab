"""Pruebas E3: la optimización no cambia resultados, la corrida tolera entradas dañadas
y el dataset publicado cumple su contrato."""
import csv
import hashlib
import json
import tempfile
import unittest
from unittest import mock
from pathlib import Path

import pandas as pd
import pandera.pandas as pa
from bs4 import BeautifulSoup

from scripts.publicar_dataset_e3 import publicar, normalizar_nivel
from src.catalogo_imdent import extraer_listado, fragmento_articulos
from src.contrato_oro import revisar_oro
from src.e1 import SCHEMA, ejecutar, extraer_producto
from src.integracion_oro import COLUMNAS_ORO
from src.validacion_lote import validar_lote

RAIZ = Path(__file__).resolve().parents[1]


def motivo_individual(schema, fila):
    """Validación fila por fila de la versión E1, usada como referencia."""
    try:
        schema.validate(pd.DataFrame([fila]), lazy=True)
        return None
    except (pa.errors.SchemaErrors, pa.errors.SchemaError) as error:
        return str(error)


def fila_oferta(**cambios):
    fila = dict(fuente='imdent_catalogo', url='https://imdent.com/stores/x/products/1',
                fecha_utc='2026-11-20T00:00:00+00:00', archivo='p.html', sha256='a' * 64,
                producto='Resina', moneda='MXN', precio=150.0)
    fila.update(cambios)
    return fila


class ValidacionLoteTest(unittest.TestCase):
    def test_mismos_motivos_que_fila_por_fila(self):
        filas = [fila_oferta(), fila_oferta(precio=-5.0), fila_oferta(precio=None), fila_oferta(precio=None),
                 fila_oferta(url='http://inseguro.test'), fila_oferta(moneda='USD', precio=None),
                 fila_oferta(fecha_utc='sin-fecha'), fila_oferta(precio=10), fila_oferta(extra='x'),
                 fila_oferta(precio=float('nan')), fila_oferta(precio=2_000_000.0)]
        esperado = [motivo_individual(SCHEMA, f) for f in filas]
        self.assertEqual(validar_lote(SCHEMA, filas), esperado)
        self.assertIsNone(esperado[0])
        self.assertTrue(all(m for m in esperado[1:]))

    def test_lote_vacio(self):
        self.assertEqual(validar_lote(SCHEMA, []), [])

    def test_reglas_son_elemento_a_elemento(self):
        # La validación por lote solo equivale a la individual si cada regla evalúa
        # cada valor por separado. Una regla agregada (p. ej. la mediana) rompería eso.
        from src.integracion_oro import ISSSTE_SCHEMA
        validas = {'fuente': 'ISSSTE', 'clave': '001', 'descripcion': 'x', 'unidad': 'PIEZA',
                   'nivel_atencion': '1er Nivel', 'grupo_terapeutico': 'g', 'indicaciones': '0',
                   'url_fuente': 'https://a.test/c.csv', 'fecha_utc': '2026-01-01T00:00:00+00:00',
                   'archivo': 'c.csv', 'sha256': 'a' * 64, 'linea': 2}
        for schema, fila in ((SCHEMA, fila_oferta()), (ISSSTE_SCHEMA, validas)):
            for nombre, columna in schema.columns.items():
                serie = pd.Series([fila[nombre]] * 3)
                for regla in columna.checks:
                    salida = regla(serie).check_output
                    self.assertEqual(len(salida), 3, f'{nombre}: {regla}')


class AnalisisRecortadoTest(unittest.TestCase):
    def test_fragmento_igual_a_documento_completo_en_capturas_reales(self):
        paginas = sorted((RAIZ / 'datos/bronce/imd_catalogo').glob('*/pagina-*.html'))[:5]
        if not paginas:
            self.skipTest('Sin capturas Imdent locales')
        for pagina in paginas:
            html = pagina.read_text(encoding='utf-8')
            meta = json.loads((pagina.parent / 'manifiesto.json').read_text(encoding='utf-8-sig'))
            url = next(x['url'] for x in meta['paginas'] if x.get('archivo') == pagina.name)
            base = url.split('?', 1)[0]
            recorte = fragmento_articulos(html)
            self.assertLess(len(recorte), len(html))
            # El recorte quita comentarios y scripts de las tarjetas; lo que importa es que
            # la extracción sea idéntica a la del documento completo.
            with mock.patch('src.catalogo_imdent.fragmento_articulos', return_value=None):
                completo = extraer_listado(html, base)
            self.assertEqual(extraer_listado(html, base), completo)
            self.assertEqual(len(completo), len(BeautifulSoup(html, 'html.parser').select('article[data-view="list"]')))

    def test_articulo_anidado_usa_documento_completo(self):
        html = '<article data-view="list"><h3>A</h3><article>x</article></article>'
        self.assertIsNone(fragmento_articulos(html))

    def tarjeta(self, nombre, precio='150,00 MXN'):
        return (f'<article data-view="list" id="c-{nombre}"><a href="/stores/deposito-dental-dentac/products/{nombre}">'
                f'<h3>{nombre}</h3></a><p><span class="font-bold">{precio}</span></p></article>')

    def comparar_con_documento_completo(self, html):
        base = 'https://imdent.com/stores/deposito-dental-dentac'
        completo = [str(a) for a in BeautifulSoup(html, 'html.parser').select('article[data-view="list"]')]
        recorte = fragmento_articulos(html)
        if recorte is not None:
            self.assertEqual(len(completo), len(BeautifulSoup(recorte, 'html.parser').select('article[data-view="list"]')))
        self.assertEqual(len(extraer_listado(html, base)), len(completo))

    def test_tarjeta_dentro_de_comentario_no_cuenta(self):
        html = '<body><!-- ' + self.tarjeta('vieja') + ' -->' + self.tarjeta('real') + '</body>'
        self.comparar_con_documento_completo(html)
        self.assertEqual(len(extraer_listado(html, 'https://imdent.com/stores/deposito-dental-dentac')), 1)

    def test_cierre_de_article_dentro_de_script_no_corta_la_tarjeta(self):
        tarjeta = self.tarjeta('a').replace('</a>', '</a><script>var s = "</article>";</script>')
        html = '<body>' + tarjeta + self.tarjeta('b') + '</body>'
        self.comparar_con_documento_completo(html)
        self.assertEqual([x['producto'] for x in extraer_listado(html, 'https://imdent.com/stores/deposito-dental-dentac')],
                         ['a', 'b'])

    def test_comentario_sin_cerrar_usa_documento_completo(self):
        self.assertIsNone(fragmento_articulos(self.tarjeta('a') + '<!-- sin cierre'))

    def test_jsonld_igual_con_recorte_de_scripts(self):
        producto = {'@type': 'Product', 'name': 'Guantes', 'offers': {'@type': 'Offer', 'price': '99.5',
                                                                       'priceCurrency': 'MXN'}}
        html = ('<html><head><style>p{}</style></head><body><div>' * 50 +
                '<script type="application/ld+json">' + json.dumps(producto) + '</script>' +
                '<script>var a = 1;</script></body></html>')
        self.assertEqual(extraer_producto(html), {'producto': 'Guantes', 'moneda': 'MXN', 'precio': 99.5})

    def test_jsonld_comentado_no_se_extrae(self):
        bloque = '<script type="application/ld+json">' + json.dumps(
            {'@type': 'Product', 'name': 'Viejo', 'offers': {'@type': 'Offer', 'price': '1', 'priceCurrency': 'MXN'}}) + '</script>'
        with self.assertRaises(ValueError):
            extraer_producto('<html><!-- ' + bloque + ' --></html>')
        real = bloque.replace('Viejo', 'Real')
        self.assertEqual(extraer_producto('<html><!-- ' + bloque + ' -->' + real + '</html>')['producto'], 'Real')

    def test_comentario_dentro_de_script_no_oculta_el_jsonld(self):
        html = ('<script>var x = "<!--";</script><script type="application/ld+json">' + json.dumps(
            {'@type': 'Product', 'name': 'G', 'offers': {'@type': 'Offer', 'price': '2', 'priceCurrency': 'MXN'}})
            + '</script><p>--></p>')
        self.assertEqual(extraer_producto(html)['producto'], 'G')


class RobustezTest(unittest.TestCase):
    def preparar(self, base):
        bueno = base / 'bronce' / 'a'
        bueno.mkdir(parents=True)
        html = ('<script type="application/ld+json">' + json.dumps(
            {'@type': 'Product', 'name': 'X', 'offers': {'@type': 'Offer', 'price': '4', 'priceCurrency': 'MXN'}})
            + '</script>')
        (bueno / 'x.html').write_text(html, encoding='utf-8')
        entrada = dict(fuente='x', estado='ok', archivo='x.html', sha256=hashlib.sha256(html.encode()).hexdigest(),
                       url='https://x.test', consultado_utc='2026-01-01T00:00:00+00:00')
        (bueno / 'manifiesto.json').write_text(json.dumps([entrada]), encoding='utf-8')
        return base / 'bronce'

    def test_manifiesto_corrupto_no_detiene_la_corrida(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            bronce = self.preparar(base)
            (bronce / 'b').mkdir()
            (bronce / 'b' / 'manifiesto.json').write_text('[{"estado": "ok"', encoding='utf-8')
            imd = base / 'imd' / 'c'
            imd.mkdir(parents=True)
            (imd / 'manifiesto.json').write_text(json.dumps({'version': 99, 'paginas': []}), encoding='utf-8')
            resumen = ejecutar(bronce, base / 'salida', imdent_bronce=base / 'imd')
            self.assertEqual(resumen['validos'], 1)
            self.assertEqual({e['fuente'] for e in resumen['errores_entrada']}, {'odontologia', 'imd_catalogo'})
            self.assertTrue((base / 'salida' / 'oro_inventario.csv').exists())

    def test_salida_existente_se_rechaza_antes_de_procesar(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            bronce = self.preparar(base)
            (base / 'salida').mkdir()
            with self.assertRaises(FileExistsError):
                ejecutar(bronce, base / 'salida')


def fila_oro(**cambios):
    fila = {c: '' for c in COLUMNAS_ORO}
    fila.update(tipo_registro='oferta_comercial', identificador='https://a.test/1', fuente='imdent_catalogo',
                producto='Resina', categoria='resinas', precio_observado_mxn='150.0',
                fecha_utc='2026-11-29T00:00:00+00:00', url='https://a.test/1', sha256='a' * 64,
                archivo_bronce='datos/bronce/x.html', registro_origen='card-1',
                estado_vinculo_issste='sin_correspondencia')
    fila.update(cambios)
    return fila


def fila_issste(**cambios):
    base = dict(tipo_registro='catalogo_issste', identificador='001|1er Nivel', fuente='ISSSTE',
                precio_observado_mxn='', url='https://issste.test/c.csv', nivel_atencion='1 er Nivel',
                clave_issste_verificada='001', estado_vinculo_issste='registro_issste', registro_origen='2')
    base.update(cambios)
    return fila_oro(**base)


class ContratoOroTest(unittest.TestCase):
    def test_filas_validas_no_tienen_violaciones(self):
        self.assertEqual(revisar_oro([fila_oro(), fila_issste()]), [])

    def test_detecta_duplicado_precio_issste_y_precio_invalido(self):
        reglas = {v['regla'] for v in revisar_oro([
            fila_oro(), fila_oro(), fila_issste(precio_observado_mxn='10'),
            fila_oro(identificador='https://a.test/2', precio_observado_mxn='0'),
            fila_oro(identificador='https://a.test/3', fecha_utc='2026-11-29')])}
        self.assertIn('tipo_registro + identificador duplicado', reglas)
        self.assertIn('registro ISSSTE con precio (la fuente no publica precios)', reglas)
        self.assertIn('precio_observado_mxn fuera de (0, 1,000,000]', reglas)
        self.assertIn('fecha_utc sin zona horaria o inválida', reglas)


class PublicacionTest(unittest.TestCase):
    def escribir(self, carpeta, filas):
        carpeta.mkdir()
        with (carpeta / 'oro_inventario.csv').open('w', encoding='utf-8-sig', newline='') as archivo:
            escritor = csv.DictWriter(archivo, fieldnames=COLUMNAS_ORO)
            escritor.writeheader()
            escritor.writerows(filas)

    def test_publica_normaliza_nivel_y_firma_archivos(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            self.escribir(base / 'salida', [fila_oro(), fila_issste()])
            resultado = publicar(base / 'salida', base / 'publicado')
            self.assertEqual(resultado['conteos'], {'oferta_comercial': 1, 'catalogo_issste': 1})
            with (base / 'publicado' / 'oro_inventario.csv').open(encoding='utf-8', newline='') as archivo:
                filas = list(csv.DictReader(archivo))
            self.assertEqual(filas[1]['nivel_atencion'], '1 er Nivel')
            self.assertEqual(filas[1]['nivel_atencion_normalizado'], '1er Nivel')
            self.assertEqual(filas[0]['nivel_atencion_normalizado'], '')
            for linea in (base / 'publicado' / 'SHA256SUMS.txt').read_text(encoding='utf-8').splitlines():
                huella, nombre = linea.split('  ')
                self.assertEqual(hashlib.sha256((base / 'publicado' / nombre).read_bytes()).hexdigest(), huella)
            paquete = json.loads((base / 'publicado' / 'datapackage.json').read_text(encoding='utf-8'))
            self.assertEqual(paquete['compilationLicense']['name'], 'CC-BY-4.0')
            self.assertEqual(paquete['redistributionStatus'], 'pending_source_clearance')
            self.assertNotIn('licenses', paquete)

    def test_no_publica_si_el_contrato_falla(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            self.escribir(base / 'salida', [fila_oro(), fila_oro()])
            with self.assertRaises(ValueError):
                publicar(base / 'salida', base / 'publicado')
            self.assertFalse((base / 'publicado').exists())

    def test_no_sobrescribe_carpeta_ajena_ni_publica_con_errores_de_entrada(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            self.escribir(base / 'salida', [fila_oro(), fila_issste()])
            ajena = base / 'ajena'
            ajena.mkdir()
            (ajena / 'importante.txt').write_text('no borrar', encoding='utf-8')
            with self.assertRaises(ValueError):
                publicar(base / 'salida', ajena)
            self.assertTrue((ajena / 'importante.txt').exists())
            publicar(base / 'salida', base / 'publicado')
            publicar(base / 'salida', base / 'publicado')
            (base / 'salida' / 'resumen.json').write_text(
                json.dumps({'errores_entrada': [{'fuente': 'issste', 'motivo': 'hash'}]}), encoding='utf-8')
            with self.assertRaises(ValueError):
                publicar(base / 'salida', base / 'otra')
            self.assertFalse((base / 'otra').exists())
            publicar(base / 'salida', base / 'otra', permitir_errores_entrada=True)
            paquete = json.loads((base / 'otra' / 'datapackage.json').read_text(encoding='utf-8'))
            self.assertEqual(len(paquete['pipeline']['errores_entrada']), 1)

    def test_grafia_ambigua_no_se_corrige(self):
        self.assertEqual(normalizar_nivel({'tipo_registro': 'catalogo_issste', 'nivel_atencion': '3ro y 3er Nivel'}),
                         'ambiguo_revisar')
        self.assertEqual(normalizar_nivel({'tipo_registro': 'catalogo_issste', 'nivel_atencion': '2º y 3er Nivel'}),
                         '2do y 3er Nivel')


if __name__ == '__main__':
    unittest.main()
