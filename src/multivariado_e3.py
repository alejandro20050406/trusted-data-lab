"""Análisis multivariado de E3 sobre la capa Oro publicada.

Unidad de análisis: una ficha de producto de Imdent (última oferta válida por URL en
`datos/publicado/e3/oro_inventario.csv`). Grupos: las tres tiendas de Imdent que publican
precio. Todas las funciones son puras y deterministas; el script
`scripts/analisis_multivariado_e3.py` las encadena y escribe las salidas.
"""
import math
import re

import numpy as np
import pandas as pd
from scipy import stats

FUENTE_ANALIZADA = 'imdent_catalogo'

# Nombre corto de cada tienda para tablas, gráficas y tablero.
NOMBRES_TIENDA = {
    'deposito-dental-q-narvarte': 'Q Narvarte',
    'ddc-deposito-dental-del-caribe': 'Del Caribe',
    'deposito-dental-goldentist': 'Goldentist',
}

VARIABLES = ['log_precio', 'desv_categoria', 'log_surtido', 'palabras_nombre', 'digitos_nombre']

DICCIONARIO = [
    ('log_precio', 'log10 del precio publicado en MXN (precio_observado_mxn).',
     'Nivel de precio. Se usa el logaritmo porque los precios van de unos pesos a cientos de miles.'),
    ('desv_categoria', 'log10(precio) menos la mediana de log10(precio) de su categoría, '
     'calculada con las fichas de las tres tiendas.',
     'Caro (positivo) o barato (negativo) frente a productos de su mismo tipo. En sin_clasificar la '
     'referencia es el conjunto de productos no clasificados, que no es un tipo homogéneo.'),
    ('log_surtido', 'log10 del número de fichas con precio de la misma categoría en la misma tienda.',
     'Amplitud del surtido alrededor del producto: cuántas alternativas del mismo tipo ofrece esa tienda.'),
    ('palabras_nombre', 'Número de palabras del nombre publicado.',
     'Detalle de la ficha: nombres largos suelen incluir marca, presentación o variante.'),
    ('digitos_nombre', 'Número de caracteres numéricos del nombre publicado.',
     'Especificidad técnica: tallas, calibres, tonos, contenido o medidas escritas en el nombre.'),
]


def construir_matriz(oro):
    """Devuelve (matriz, excluidas) a partir del DataFrame de oro_inventario.csv.

    La matriz tiene una fila por ficha de Imdent con precio, el grupo (tienda) y las cinco
    variables. `excluidas` cuenta por motivo las filas que no entran.
    """
    excluidas = {}
    ofertas = oro[oro['tipo_registro'] == 'oferta_comercial']
    excluidas['catalogo_issste_sin_precio'] = int((oro['tipo_registro'] == 'catalogo_issste').sum())
    otras = ofertas[ofertas['fuente'] != FUENTE_ANALIZADA]
    excluidas['otras_fuentes_una_ficha'] = int(len(otras))
    datos = ofertas[ofertas['fuente'] == FUENTE_ANALIZADA].copy()
    precio = pd.to_numeric(datos['precio_observado_mxn'], errors='coerce')
    sin_precio = ~(precio > 0)
    excluidas['imdent_sin_precio_valido'] = int(sin_precio.sum())
    datos = datos[~sin_precio].copy()
    datos['precio'] = precio[~sin_precio]
    fuera = ~datos['tienda_imdent'].isin(NOMBRES_TIENDA)
    excluidas['imdent_tienda_no_configurada'] = int(fuera.sum())
    datos = datos[~fuera].copy()

    datos['log_precio'] = np.log10(datos['precio'])
    mediana_cat = datos.groupby('categoria')['log_precio'].transform('median')
    datos['desv_categoria'] = datos['log_precio'] - mediana_cat
    surtido = datos.groupby(['tienda_imdent', 'categoria'])['identificador'].transform('count')
    datos['log_surtido'] = np.log10(surtido)
    nombre = datos['producto'].fillna('').astype(str)
    datos['palabras_nombre'] = nombre.str.split().str.len().astype(float)
    datos['digitos_nombre'] = nombre.map(lambda t: float(sum(ch.isdigit() for ch in t)))
    datos['grupo'] = datos['tienda_imdent'].map(NOMBRES_TIENDA)
    columnas = ['identificador', 'producto', 'categoria', 'grupo', 'precio'] + VARIABLES
    matriz = datos[columnas].sort_values(['grupo', 'identificador']).reset_index(drop=True)
    return matriz, excluidas


def covarianzas_correlaciones(x):
    df = pd.DataFrame(x)
    return df.cov(ddof=1), df.corr()


def mardia(x):
    """Prueba de Mardia (asimetría y curtosis), con la misma convención que el paquete MVN de R.

    Usa la covarianza de máxima verosimilitud (divisor n). Para n < 20 aplica la corrección de
    muestra pequeña a la asimetría.
    """
    x = np.asarray(x, dtype=float)
    n, p = x.shape
    centrada = x - x.mean(axis=0)
    s = centrada.T @ centrada / n
    d = centrada @ np.linalg.inv(s) @ centrada.T
    b1 = float((d ** 3).sum() / n ** 2)
    b2 = float((np.diag(d) ** 2).sum() / n)
    gl = p * (p + 1) * (p + 2) / 6
    if n < 20:
        k = ((p + 1) * (n + 1) * (n + 3)) / (n * ((n + 1) * (p + 1) - 6))
        asim = n * k * b1 / 6
    else:
        asim = n * b1 / 6
    curt = (b2 - p * (p + 2)) / math.sqrt(8 * p * (p + 2) / n)
    return {
        'n': n, 'p': p, 'b1p': b1, 'b2p': b2,
        'asimetria_estadistico': float(asim), 'asimetria_gl': gl,
        'asimetria_p': float(stats.chi2.sf(asim, gl)),
        'curtosis_z': float(curt), 'curtosis_p': float(2 * stats.norm.sf(abs(curt))),
    }


def mahalanobis_qq(x):
    """Distancias de Mahalanobis al cuadrado ordenadas y cuantiles teóricos chi-cuadrada(p)."""
    x = np.asarray(x, dtype=float)
    n, p = x.shape
    centrada = x - x.mean(axis=0)
    inv = np.linalg.inv(np.cov(x, rowvar=False, ddof=1))
    d2 = np.einsum('ij,jk,ik->i', centrada, inv, centrada)
    teoricos = stats.chi2.ppf((np.arange(1, n + 1) - 0.5) / n, p)
    return np.sort(d2), teoricos


def box_m(x, grupos):
    """M de Box para homogeneidad de matrices de covarianza, aproximación chi-cuadrada.

    Devuelve None en el estadístico si alguna matriz de grupo es singular.
    """
    x = np.asarray(x, dtype=float)
    grupos = np.asarray(grupos)
    niveles = sorted(set(grupos))
    p, g, total = x.shape[1], len(niveles), len(x)
    covs, ns = [], []
    for nivel in niveles:
        sub = x[grupos == nivel]
        ns.append(len(sub))
        covs.append(np.cov(sub, rowvar=False, ddof=1))
    agrupada = sum((n - 1) * c for n, c in zip(ns, covs)) / (total - g)
    matrices = covs + [agrupada]
    signos = [np.linalg.slogdet(c) for c in matrices]
    if any(np.linalg.matrix_rank(c) < p or signo <= 0 for c, (signo, _) in zip(matrices, signos)):
        return {'M': None, 'chi2': None, 'gl': None, 'p': None, 'n_por_grupo': dict(zip(niveles, ns))}
    logdets = [ld for _, ld in signos]
    m = (total - g) * logdets[-1] - sum((n - 1) * ld for n, ld in zip(ns, logdets[:-1]))
    c = ((2 * p ** 2 + 3 * p - 1) / (6 * (p + 1) * (g - 1))) * (
        sum(1 / (n - 1) for n in ns) - 1 / (total - g))
    chi = m * (1 - c)
    gl = p * (p + 1) * (g - 1) / 2
    return {'M': float(m), 'chi2': float(chi), 'gl': gl, 'p': float(stats.chi2.sf(chi, gl)),
            'n_por_grupo': dict(zip(niveles, ns))}


def pca(x, nombres):
    """PCA sobre datos estandarizados (matriz de correlaciones).

    Las cargas son correlaciones variable-componente (vector propio por raíz del valor propio).
    El signo de cada componente se fija para que su carga de mayor magnitud sea positiva.
    """
    x = np.asarray(x, dtype=float)
    z = (x - x.mean(axis=0)) / x.std(axis=0, ddof=1)
    corr = np.corrcoef(z, rowvar=False)
    valores, vectores = np.linalg.eigh(corr)
    orden = np.argsort(valores)[::-1]
    valores, vectores = valores[orden], vectores[:, orden]
    for j in range(vectores.shape[1]):
        if vectores[np.argmax(np.abs(vectores[:, j])), j] < 0:
            vectores[:, j] *= -1
    puntajes = z @ vectores
    etiquetas = [f'CP{j + 1}' for j in range(len(valores))]
    cargas = pd.DataFrame(vectores * np.sqrt(valores), index=nombres, columns=etiquetas)
    varianza = pd.DataFrame({
        'componente': etiquetas,
        'valor_propio': valores,
        'varianza_explicada': valores / valores.sum(),
        'varianza_acumulada': np.cumsum(valores) / valores.sum(),
    })
    return {'valores': valores, 'vectores': vectores, 'cargas': cargas, 'varianza': varianza,
            'puntajes': pd.DataFrame(puntajes, columns=etiquetas)}


def nombre_respaldado(cargas, componente, variables, umbral=0.5):
    """True si todas las variables que sustentan el nombre cargan con |r| >= umbral."""
    return all(abs(cargas.loc[v, componente]) >= umbral for v in variables)


def manova(datos, respuestas, factor='grupo'):
    """MANOVA de una vía con statsmodels. Devuelve Wilks y Pillai con F, gl y p."""
    from statsmodels.multivariate.manova import MANOVA
    formula = ' + '.join(respuestas) + f' ~ C({factor})'
    prueba = MANOVA.from_formula(formula, data=datos).mv_test()
    tabla = prueba.results[f'C({factor})']['stat']
    salida = {}
    for clave, fila in (('wilks', "Wilks' lambda"), ('pillai', "Pillai's trace")):
        r = tabla.loc[fila]
        salida[clave] = {'valor': float(r['Value']), 'F': float(r['F Value']),
                         'gl_num': float(r['Num DF']), 'gl_den': float(r['Den DF']),
                         'p': float(r['Pr > F'])}
    return salida


def traza_pillai(x, grupos):
    """Traza de Pillai calculada directamente: tr(H (H + E)^-1)."""
    x = np.asarray(x, dtype=float)
    grupos = np.asarray(grupos)
    media = x.mean(axis=0)
    h = np.zeros((x.shape[1], x.shape[1]))
    e = np.zeros_like(h)
    for nivel in np.unique(grupos):
        sub = x[grupos == nivel]
        dif = (sub.mean(axis=0) - media)[:, None]
        h += len(sub) * dif @ dif.T
        c = sub - sub.mean(axis=0)
        e += c.T @ c
    return float(np.trace(h @ np.linalg.inv(h + e)))


def pillai_permutacion(x, grupos, permutaciones=999, semilla=20261130):
    """p de la traza de Pillai por permutación de etiquetas; no supone normalidad."""
    rng = np.random.default_rng(semilla)
    grupos = np.asarray(grupos)
    observado = traza_pillai(x, grupos)
    mayores = sum(traza_pillai(x, rng.permutation(grupos)) >= observado for _ in range(permutaciones))
    return {'pillai': observado, 'permutaciones': permutaciones, 'semilla': semilla,
            'p': (mayores + 1) / (permutaciones + 1)}


def anovas_separados(datos, respuestas, factor='grupo'):
    """ANOVA de una vía por variable, solo para contrastar con el MANOVA."""
    filas = []
    for v in respuestas:
        muestras = [g[v].to_numpy() for _, g in datos.groupby(factor)]
        f, p = stats.f_oneway(*muestras)
        filas.append({'variable': v, 'F': float(f), 'p': float(p)})
    return pd.DataFrame(filas)


def error_familia(k, alfa=0.05):
    """Probabilidad de al menos un falso positivo en k pruebas independientes a nivel alfa."""
    return 1 - (1 - alfa) ** k


def limpiar_nombre(texto, largo=70):
    texto = re.sub(r'\s+', ' ', str(texto)).strip()
    return texto if len(texto) <= largo else texto[:largo - 1] + '…'
