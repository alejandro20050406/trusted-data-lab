"""Reintenta fuentes incompletas sin mezclar intentos parciales con Bronce.

Un rechazo del sitio (HTTP 401, 403 o 451) no es un fallo transitorio: la fuente
se registra como rechazada y no se vuelve a pedir en esta ejecución. Lo mismo pasa
cuando el runner no tiene ruta de red hacia el sitio (Errno 101): se registra como
sin red y no se reintenta.

Las fuentes opcionales se intentan igual que las demás, pero si al final quedan
rechazadas o incompletas la captura no falla: queda constancia en la bitácora.
"""
import datetime as dt
import json
import shutil
import time
from pathlib import Path

from scripts.captura_dental import AccesoRechazado, FalloSinReintento, RedInalcanzable

# Imdent rechaza al runner desde el 10 de diciembre de 2026 (HTTP 403) y la ficha de
# Dentalink Market responde HTTP 404 desde el 14 de diciembre de 2026; por decisión del
# proyecto ambas fichas (y los catálogos de imdent) son opcionales en la captura programada.
FICHAS_DENTALES_OPCIONALES = frozenset({'imdent', 'dentalink_market'})


def recolectar(fuentes, intentos, esperas=(60, 300, 900), dormir=time.sleep, opcionales=frozenset()):
    pendientes = dict(fuentes)
    rechazadas = {}
    sin_red = {}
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
            except FalloSinReintento as error:
                tipo_error = type(error).__name__
                rechazo = str(error)
                if isinstance(error, RedInalcanzable):
                    print(f'{nombre}: sin ruta de red hacia el sitio ({error}); no se reintenta', flush=True)
                else:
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
                'estado': ('completa' if completa else 'sin_red' if tipo_error == RedInalcanzable.__name__
                           else 'rechazada' if rechazo else 'incompleta'),
                'tipo_error': tipo_error,
            }
            if nombre in opcionales:
                registro['opcional'] = True
            if rechazo:
                registro['detalle'] = rechazo
            with (ruta_ejecucion / 'bitacora.jsonl').open('a', encoding='utf-8') as archivo:
                archivo.write(json.dumps(registro, ensure_ascii=False) + '\n')
            if completa:
                bronce.mkdir(parents=True, exist_ok=True)
                shutil.copytree(destino, bronce / f'{ejecucion}-{nombre}')
                del pendientes[nombre]
            elif rechazo:
                destino_fallo = sin_red if tipo_error == RedInalcanzable.__name__ else rechazadas
                destino_fallo[nombre] = rechazo
                del pendientes[nombre]
        if not pendientes:
            break
        if numero <= len(esperas):
            print(f'Pendientes: {", ".join(pendientes)}. Reintento en {esperas[numero-1]} s.', flush=True)
            dormir(esperas[numero-1])
    if rechazadas:
        print(f'Fuentes rechazadas por el sitio: {", ".join(rechazadas)}', flush=True)
    if sin_red:
        print(f'Fuentes sin ruta de red: {", ".join(sin_red)}', flush=True)
    if pendientes:
        print(f'Fuentes incompletas: {", ".join(pendientes)}', flush=True)
    faltantes = [nombre for nombre in [*rechazadas, *sin_red, *pendientes] if nombre not in opcionales]
    omitidas = [nombre for nombre in [*rechazadas, *sin_red, *pendientes] if nombre in opcionales]
    if omitidas:
        print(f'Fuentes opcionales sin capturar (no detienen la captura): {", ".join(omitidas)}', flush=True)
    return not faltantes


def main():
    from scripts.captura_dental import capturar as capturar_dental
    from scripts.captura_imdent import capturar as capturar_catalogo
    from scripts.captura_depositos import FUENTES as DEPOSITOS, capturar as capturar_deposito
    from src.catalogo_imdent import TIENDAS

    def dental(destino):
        # Las fichas opcionales (imdent y Dentalink Market), si fallan, quedan registradas
        # como error en el manifiesto y E1 las omite; las demás siguen siendo obligatorias.
        # Un rechazo o una página que ya no existe no se arreglan reintentando.
        resultados = [item for item in capturar_dental(destino)
                      if item['fuente'] not in FICHAS_DENTALES_OPCIONALES]
        rechazos = [f"{item['fuente']} respondió HTTP {item['rechazo_http']}"
                    for item in resultados if item.get('rechazo_http')]
        rechazos += [f"{item['fuente']} ya no existe (HTTP {item['pagina_retirada']})"
                     for item in resultados if item.get('pagina_retirada')]
        if rechazos:
            raise AccesoRechazado('; '.join(rechazos))
        sin_ruta = [item['fuente'] for item in resultados if item.get('red_inalcanzable')]
        if sin_ruta:
            raise RedInalcanzable(', '.join(sin_ruta) + ' sin ruta de red (Errno 101)')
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
    return 0 if recolectar(fuentes, Path('intentos-captura'), opcionales=set(TIENDAS)) else 1


if __name__ == '__main__':
    raise SystemExit(main())
