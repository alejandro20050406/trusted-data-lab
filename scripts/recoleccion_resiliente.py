"""Reintenta fuentes incompletas sin mezclar intentos parciales con Bronce.

Un rechazo del sitio (HTTP 401, 403 o 451) no es un fallo transitorio: la fuente
se registra como rechazada y no se vuelve a pedir en esta ejecución.
"""
import datetime as dt
import json
import shutil
import time
from pathlib import Path

from scripts.captura_dental import AccesoRechazado


def recolectar(fuentes, intentos, esperas=(60, 300, 900), dormir=time.sleep):
    pendientes = dict(fuentes)
    rechazadas = {}
    ejecucion = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    ruta_ejecucion = intentos / ejecucion
    ruta_ejecucion.mkdir(parents=True)
    for numero in range(1, len(esperas) + 2):
        for nombre, (capturar, bronce) in list(pendientes.items()):
            destino = ruta_ejecucion / f'intento-{numero}' / nombre
            print(f'Intento {numero}: {nombre}', flush=True)
            inicio_utc = dt.datetime.now(dt.timezone.utc)
            inicio = time.perf_counter()
            tipo_error = None
            rechazo = None
            try:
                completa = capturar(destino)
            except AccesoRechazado as error:
                tipo_error = type(error).__name__
                rechazo = str(error)
                print(f'{nombre}: acceso rechazado por el sitio ({error}); no se reintenta', flush=True)
                completa = False
            except (OSError, ValueError) as error:
                tipo_error = type(error).__name__
                print(f'{nombre}: {tipo_error}', flush=True)
                completa = False
            registro = {
                'intento': numero, 'fuente': nombre, 'inicio_utc': inicio_utc.isoformat(),
                'fin_utc': dt.datetime.now(dt.timezone.utc).isoformat(),
                'duracion_segundos': time.perf_counter() - inicio,
                'estado': 'completa' if completa else 'rechazada' if rechazo else 'incompleta',
                'tipo_error': tipo_error,
            }
            if rechazo:
                registro['detalle'] = rechazo
            with (ruta_ejecucion / 'bitacora.jsonl').open('a', encoding='utf-8') as archivo:
                archivo.write(json.dumps(registro, ensure_ascii=False) + '\n')
            if completa:
                bronce.mkdir(parents=True, exist_ok=True)
                shutil.copytree(destino, bronce / f'{ejecucion}-{nombre}')
                del pendientes[nombre]
            elif rechazo:
                rechazadas[nombre] = rechazo
                del pendientes[nombre]
        if not pendientes:
            break
        if numero <= len(esperas):
            print(f'Pendientes: {", ".join(pendientes)}. Reintento en {esperas[numero-1]} s.', flush=True)
            dormir(esperas[numero-1])
    if rechazadas:
        print(f'Fuentes rechazadas por el sitio: {", ".join(rechazadas)}', flush=True)
    if pendientes:
        print(f'Fuentes incompletas: {", ".join(pendientes)}', flush=True)
    return not pendientes and not rechazadas


def main():
    from scripts.captura_dental import capturar as capturar_dental
    from scripts.captura_imdent import capturar as capturar_catalogo
    from scripts.captura_depositos import FUENTES as DEPOSITOS, capturar as capturar_deposito
    from src.catalogo_imdent import TIENDAS

    def dental(destino):
        resultados = capturar_dental(destino)
        rechazos = [f"{item['fuente']} respondió HTTP {item['rechazo_http']}"
                    for item in resultados if item.get('rechazo_http')]
        if rechazos:
            raise AccesoRechazado('; '.join(rechazos))
        return all(item['estado'] == 'ok' for item in resultados)

    fuentes = {'odontologia': (dental, Path('datos/bronce/odontologia'))}
    for tienda in TIENDAS:
        def catalogo(destino, slug=tienda):
            return capturar_catalogo(destino, base='https://imdent.com/stores/' + slug)
        fuentes[tienda] = (catalogo, Path('datos/bronce/imd_catalogo'))
    for nombre in DEPOSITOS:
        def deposito(destino, fuente=nombre):
            return capturar_deposito(destino, fuente)
        fuentes[nombre] = (deposito, Path('datos/bronce/odontologia'))
    return 0 if recolectar(fuentes, Path('intentos-captura')) else 1


if __name__ == '__main__':
    raise SystemExit(main())
