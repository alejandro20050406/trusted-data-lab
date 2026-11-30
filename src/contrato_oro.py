"""Contrato de la capa Oro publicada: reglas que debe cumplir cada fila de oro_inventario.csv.

Se aplica sobre el CSV ya escrito (todas las columnas como texto), de modo que valida lo
mismo que recibirá un tercero. Devuelve la lista de violaciones; vacía significa que el
archivo puede publicarse.
"""
import datetime as dt
import math
import re

from src.validacion_e1 import url_https_valida

TIPOS = {'oferta_comercial', 'catalogo_issste'}
ESTADOS = {'exacta_revisada', 'conflicto_correspondencias', 'sin_correspondencia', 'registro_issste'}
OBLIGATORIOS = ('tipo_registro', 'identificador', 'fuente', 'producto', 'categoria', 'fecha_utc',
                'sha256', 'archivo_bronce', 'registro_origen', 'estado_vinculo_issste')
SHA256 = re.compile(r'^[0-9a-f]{64}$')


def _fecha_con_zona(valor):
    try:
        return dt.datetime.fromisoformat(valor.replace('Z', '+00:00')).utcoffset() is not None
    except (ValueError, AttributeError):
        return False


def _precio(valor):
    try:
        numero = float(valor)
    except (TypeError, ValueError):
        return None
    return numero if math.isfinite(numero) else None


def revisar_oro(filas):
    violaciones, vistos = [], set()

    def falla(numero, fila, regla):
        violaciones.append({'fila': numero, 'identificador': fila.get('identificador', ''), 'regla': regla})

    for numero, fila in enumerate(filas, start=2):
        for campo in OBLIGATORIOS:
            if not str(fila.get(campo) or '').strip():
                falla(numero, fila, f'{campo} vacío')
        tipo = fila.get('tipo_registro', '')
        if tipo not in TIPOS:
            falla(numero, fila, 'tipo_registro no reconocido')
        llave = (tipo, fila.get('identificador', ''))
        if llave in vistos:
            falla(numero, fila, 'tipo_registro + identificador duplicado')
        vistos.add(llave)
        if not SHA256.match(fila.get('sha256', '')):
            falla(numero, fila, 'sha256 inválido')
        if not _fecha_con_zona(fila.get('fecha_utc', '')):
            falla(numero, fila, 'fecha_utc sin zona horaria o inválida')
        if fila.get('estado_vinculo_issste') not in ESTADOS:
            falla(numero, fila, 'estado_vinculo_issste no reconocido')
        precio = _precio(fila.get('precio_observado_mxn'))
        if tipo == 'oferta_comercial':
            if precio is None or not 0 < precio <= 1_000_000:
                falla(numero, fila, 'precio_observado_mxn fuera de (0, 1,000,000]')
            if not url_https_valida(fila.get('url', '')):
                falla(numero, fila, 'url de oferta no es HTTPS válida')
            if fila.get('estado_vinculo_issste') == 'registro_issste':
                falla(numero, fila, 'oferta con estado de catálogo ISSSTE')
        elif tipo == 'catalogo_issste':
            if str(fila.get('precio_observado_mxn') or '').strip():
                falla(numero, fila, 'registro ISSSTE con precio (la fuente no publica precios)')
            if not str(fila.get('clave_issste_verificada') or '').isdigit():
                falla(numero, fila, 'clave ISSSTE no numérica')
    return violaciones
