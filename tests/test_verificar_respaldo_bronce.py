import contextlib
import hashlib
import io
import os
import json
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from scripts import verificar_respaldo_bronce as respaldo


def _git(carpeta, *args):
    subprocess.run(['git', *args], cwd=carpeta, check=True, capture_output=True)


@contextlib.contextmanager
def _en(carpeta):
    previo = os.getcwd()
    os.chdir(carpeta)
    try:
        yield
    finally:
        os.chdir(previo)


class VerificarRespaldoBronce(unittest.TestCase):
    def _repositorio(self, corromper=False):
        carpeta = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: __import__('shutil').rmtree(carpeta, ignore_errors=True))
        lote = carpeta / 'datos' / 'bronce' / 'fuente' / '20261201T000000Z'
        lote.mkdir(parents=True)
        contenido = b'<html>ficha</html>'
        (lote / 'a.html').write_bytes(b'<html>otra</html>' if corromper else contenido)
        (lote / 'suelto.html').write_bytes(b'sin manifiesto')
        manifiesto = {'paginas': [
            {'archivo': 'a.html', 'sha256': hashlib.sha256(contenido).hexdigest()},
            {'archivo': 'falta.html', 'sha256': 'ab' * 32},
            {'url': 'sin-archivo'},
        ]}
        (lote / 'manifiesto.json').write_text(json.dumps(manifiesto), encoding='utf-8')
        _git(carpeta, 'init', '-q')
        _git(carpeta, '-c', 'user.name=t', '-c', 'user.email=t@example.invalid', 'add', '.')
        _git(carpeta, '-c', 'user.name=t', '-c', 'user.email=t@example.invalid', 'commit', '-qm', 'x')
        return carpeta

    def test_cuenta_correctas_faltantes_omitidas_y_sin_manifiesto(self):
        carpeta = self._repositorio()
        with _en(carpeta):
            resultado = respaldo.verificar('HEAD')
        fuente = resultado['fuentes']['fuente']
        self.assertEqual(fuente, {'correctas': 1, 'sin_coincidencia': 1, 'omitidas': 1, 'sin_manifiesto': 1})

    def test_detecta_archivo_alterado(self):
        carpeta = self._repositorio(corromper=True)
        with _en(carpeta):
            fuente = respaldo.verificar('HEAD')['fuentes']['fuente']
        self.assertEqual(fuente['correctas'], 0)
        self.assertEqual(fuente['sin_coincidencia'], 2)

    def test_main_escribe_salida_y_devuelve_codigo(self):
        carpeta = self._repositorio()
        salida = carpeta / 'salida.json'
        falso = {'sha_base': 'x', 'fuentes': {'f': {'sin_coincidencia': 1}}}
        with mock.patch.object(respaldo, 'verificar', return_value=falso), \
                mock.patch('sys.argv', ['x', 'HEAD', '--salida', str(salida)]), \
                redirect_stdout(io.StringIO()):
            self.assertEqual(respaldo.main(), 1)
        self.assertEqual(json.loads(salida.read_text(encoding='utf-8')), falso)


if __name__ == '__main__':
    unittest.main()
