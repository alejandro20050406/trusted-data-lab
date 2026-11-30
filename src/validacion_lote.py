"""Puerta Pandera por lote con el mismo resultado que la validación fila por fila.

La versión E1 creaba un DataFrame y ejecutaba el esquema completo por cada registro.
Aquí se valida una sola vez el lote completo y solo se revalidan individualmente los
registros que fallan, para conservar exactamente el mismo motivo de cuarentena.
"""
import pandas as pd
import pandera.pandas as pa


def _tipo_exacto(valor, dtype):
    nombre = str(dtype)
    if nombre == 'str':
        return isinstance(valor, str)
    if nombre.startswith('float'):
        return type(valor) is float
    if nombre.startswith('int'):
        return type(valor) is int
    return False


def _validar_individual(schema, fila):
    try:
        schema.validate(pd.DataFrame([fila]), lazy=True)
        return None
    except (pa.errors.SchemaErrors, pa.errors.SchemaError) as error:
        return str(error)


def validar_lote(schema, filas):
    """Devuelve una lista paralela a `filas`: None si es válida o el motivo del rechazo.

    Solo entra al lote una fila con exactamente las columnas del esquema y tipos de Python
    compatibles con su dtype; cualquier otra se valida sola, como en la versión anterior.
    Si el esquema reporta un fallo sin índice de fila (nivel columna o tabla), se vuelve
    a la validación individual de todo el lote para no atribuir mal el error.
    """
    columnas = list(schema.columns)
    esperadas = set(columnas)
    motivos = [None] * len(filas)
    lote, individuales = [], []
    for posicion, fila in enumerate(filas):
        if (isinstance(fila, dict) and set(fila) == esperadas
                and all(_tipo_exacto(fila[c], schema.columns[c].dtype) for c in columnas)):
            lote.append(posicion)
        else:
            individuales.append(posicion)
    if lote:
        df = pd.DataFrame([filas[p] for p in lote], columns=columnas)
        try:
            schema.validate(df, lazy=True)
        except pa.errors.SchemaErrors as error:
            indices = error.failure_cases['index']
            if indices.isna().any():
                individuales.extend(lote)
            else:
                individuales.extend(lote[int(i)] for i in sorted(set(indices.astype(int))))
        except pa.errors.SchemaError:
            individuales.extend(lote)
    for posiciones in _agrupar_por_firma(schema, filas, sorted(set(individuales))):
        motivo = _validar_individual(schema, filas[posiciones[0]])
        for posicion in posiciones:
            motivos[posicion] = motivo
    return motivos


def _agrupar_por_firma(schema, filas, posiciones):
    """Agrupa filas rechazadas que producirían exactamente el mismo motivo.

    Dos filas comparten motivo si tienen las mismas columnas en el mismo orden, los mismos
    tipos de Python y, validadas juntas, los mismos casos de falla (columna, regla y valor).
    Así basta una validación individual por grupo (p. ej., cientos de tarjetas sin precio).
    Lo que no puede agruparse con certeza queda en un grupo de un solo elemento.
    """
    tipos = {}
    for posicion in posiciones:
        fila = filas[posicion]
        if not isinstance(fila, dict):
            yield [posicion]
            continue
        clave = (tuple(fila), tuple(type(v).__name__ for v in fila.values()))
        tipos.setdefault(clave, []).append(posicion)
    for (columnas, _), grupo in tipos.items():
        if len(grupo) == 1:
            yield grupo
            continue
        df = pd.DataFrame([filas[p] for p in grupo], columns=list(columnas))
        try:
            schema.validate(df, lazy=True)
            casos = None
        except pa.errors.SchemaErrors as error:
            casos = error.failure_cases
        except pa.errors.SchemaError:
            casos = None
        if casos is None:
            yield from ([p] for p in grupo)
            continue
        comunes = tuple(sorted(str(tuple(x)) for x in
                               casos[casos['index'].isna()][['column', 'check', 'failure_case']].itertuples(index=False)))
        por_fila = {}
        filas_casos = casos[casos['index'].notna()]
        for indice, columna, regla, valor in zip(filas_casos['index'], filas_casos['column'],
                                                  filas_casos['check'], filas_casos['failure_case']):
            por_fila.setdefault(int(indice), []).append(str((columna, regla, valor)))
        firmas = {}
        for i, posicion in enumerate(grupo):
            firmas.setdefault((comunes, tuple(sorted(por_fila.get(i, [])))), []).append(posicion)
        yield from firmas.values()
