"""Análisis multivariado E3: matriz, normalidad, PCA, MANOVA y mapa para el tablero.

Uso, desde la raíz del repositorio:

    python -m scripts.analisis_multivariado_e3

Lee `datos/publicado/e3/oro_inventario.csv` y escribe:
- `docs/E3/multivariado/`: tablas CSV, figuras PNG y `resultados.json`;
- `docs/E3/analisis-multivariado.md`: el documento, con todas sus cifras generadas aquí;
- `consultorio/lib/observatorio/mapa-pca.json`: los datos del mapa que muestra el tablero.

Es determinista: dos corridas sobre la misma entrada producen archivos idénticos.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from src import multivariado_e3 as mv  # noqa: E402
from src.contrato_oro import revisar_oro  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
ENTRADA = RAIZ / 'datos' / 'publicado' / 'e3' / 'oro_inventario.csv'
SALIDA = RAIZ / 'docs' / 'E3' / 'multivariado'
DOCUMENTO = RAIZ / 'docs' / 'E3' / 'analisis-multivariado.md'
TABLERO = RAIZ / 'consultorio' / 'lib' / 'observatorio' / 'mapa-pca.json'

# Paleta categórica validada con todos los pares (validate_palette.js, modo claro), cada color con contraste >= 3:1 sobre blanco
# y forma distinta por grupo para no depender solo del color.
ESTILO_GRUPO = {
    'Q Narvarte': {'color': '#2a78d6', 'marcador': 'o', 'forma': 'circulo'},
    'Del Caribe': {'color': '#d4561f', 'marcador': 's', 'forma': 'cuadrado'},
    'Goldentist': {'color': '#14875e', 'marcador': '^', 'forma': 'triangulo'},
}
ETIQUETA_VARIABLE = {
    'log_precio': 'Precio (log10)',
    'desv_categoria': 'Precio frente a su categoría',
    'log_surtido': 'Surtido de su categoría (log10)',
    'palabras_nombre': 'Palabras en el nombre',
    'digitos_nombre': 'Dígitos en el nombre',
}
# Nombre de negocio de cada componente y variables que deben sustentarlo (|carga| >= 0.5).
# Si las cargas cambian y dejan de sustentarlo, el componente se publica sin nombre.
NOMBRES_COMPONENTE = {
    'CP1': ('Índice de precio relativo', ['log_precio', 'desv_categoria']),
    'CP2': ('Especificidad de la ficha', ['palabras_nombre', 'digitos_nombre']),
    'CP3': ('Amplitud del surtido', ['log_surtido']),
}
METADATOS_PNG = {'Software': None}
# Desplazamiento (puntos) y alineación de etiquetas para que no se encimen.
POSICION_ETIQUETA = {
    'log_precio': (6, -10, 'left'), 'desv_categoria': (6, 10, 'left'),
    'palabras_nombre': (6, 8, 'left'), 'digitos_nombre': (-6, 8, 'right'),
    'log_surtido': (-6, -8, 'right'),
}
POSICION_CENTRO = {'Q Narvarte': (-12, 14, 'right'), 'Del Caribe': (10, 16, 'left'),
                   'Goldentist': (12, -16, 'left')}


def _guardar(fig, nombre):
    ruta = SALIDA / nombre
    fig.savefig(ruta, dpi=150, bbox_inches='tight', metadata=METADATOS_PNG)
    plt.close(fig)
    return ruta


def _estilo_ejes(ax):
    for lado in ('top', 'right'):
        ax.spines[lado].set_visible(False)
    ax.grid(color='#e5e5e5', linewidth=0.6)
    ax.set_axisbelow(True)


def mapa_calor(matriz, titulo, nombre, formato):
    etiquetas = [ETIQUETA_VARIABLE[v] for v in matriz.columns]
    fig, ax = plt.subplots(figsize=(7, 5.6))
    limite = np.abs(matriz.to_numpy()).max()
    im = ax.imshow(matriz.to_numpy(), cmap='RdBu_r', vmin=-limite, vmax=limite)
    ax.set_xticks(range(len(etiquetas)), etiquetas, rotation=35, ha='right')
    ax.set_yticks(range(len(etiquetas)), etiquetas)
    for i in range(len(etiquetas)):
        for j in range(len(etiquetas)):
            valor = matriz.iat[i, j]
            ax.text(j, i, format(valor, formato), ha='center', va='center',
                    color='white' if abs(valor) > 0.6 * limite else '#0b0b0b', fontsize=9)
    ax.set_title(titulo)
    fig.colorbar(im, ax=ax, shrink=0.8)
    return _guardar(fig, nombre)


def figura_qq(d2, teoricos, p):
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.scatter(teoricos, d2, s=8, color='#2a78d6', alpha=0.6, linewidths=0)
    tope = teoricos.max()
    ax.plot([0, tope], [0, tope], color='#52514e', linewidth=1.2, label='Referencia y = x')
    ax.set_xlabel(f'Cuantil teórico chi-cuadrada ({p} gl)')
    ax.set_ylabel('Distancia de Mahalanobis al cuadrado')
    ax.set_title('Q-Q de distancias de Mahalanobis')
    ax.legend(frameon=False)
    _estilo_ejes(ax)
    return _guardar(fig, 'qq_mahalanobis.png')


def figura_sedimentacion(varianza):
    fig, ax = plt.subplots(figsize=(6, 4.2))
    x = np.arange(1, len(varianza) + 1)
    ax.plot(x, varianza['valor_propio'], marker='o', color='#2a78d6', linewidth=2, label='Valor propio')
    ax.axhline(1, color='#52514e', linewidth=1, linestyle='--', label='Criterio de Kaiser (1)')
    for xi, (vp, acum) in zip(x, zip(varianza['valor_propio'], varianza['varianza_acumulada'])):
        ax.annotate(f'{acum:.0%} acum.', (xi, vp), textcoords='offset points', xytext=(0, 8),
                    ha='center', fontsize=8, color='#52514e')
    ax.set_xticks(x, varianza['componente'])
    ax.set_ylabel('Valor propio')
    ax.set_title('Gráfica de sedimentación')
    ax.legend(frameon=False)
    _estilo_ejes(ax)
    return _guardar(fig, 'sedimentacion.png')


def _dispersion_por_grupo(ax, puntos):
    for grupo, estilo in ESTILO_GRUPO.items():
        sub = puntos[puntos['grupo'] == grupo]
        ax.scatter(sub['CP1'], sub['CP2'], s=14 if grupo == 'Goldentist' else 7,
                   marker=estilo['marcador'], color=estilo['color'], alpha=0.7, linewidths=0,
                   label=f'{grupo} (n = {len(sub):,})')


def figura_biplot(puntos, cargas, varianza, nombres):
    fig, ax = plt.subplots(figsize=(7.5, 6))
    _dispersion_por_grupo(ax, puntos)
    escala = 0.8 * min(np.abs(puntos[['CP1', 'CP2']]).quantile(0.98))
    for v in cargas.index:
        x, y = cargas.loc[v, 'CP1'] * escala, cargas.loc[v, 'CP2'] * escala
        ax.annotate('', xy=(x, y), xytext=(0, 0),
                    arrowprops={'arrowstyle': '->', 'color': '#0b0b0b', 'linewidth': 1.4})
        dx, dy, ha = POSICION_ETIQUETA.get(v, (0, 8, 'center'))
        ax.annotate(ETIQUETA_VARIABLE[v], (x, y), textcoords='offset points', xytext=(dx, dy),
                    fontsize=8.5, color='#0b0b0b', ha=ha, va='center',
                    bbox={'boxstyle': 'round,pad=0.2', 'fc': 'white', 'ec': 'none', 'alpha': 0.85})
    ax.set_xlabel(f"CP1 · {nombres['CP1']} ({varianza.loc[0, 'varianza_explicada']:.1%})")
    ax.set_ylabel(f"CP2 · {nombres['CP2']} ({varianza.loc[1, 'varianza_explicada']:.1%})")
    ax.set_title('Biplot: fichas de producto y cargas de las variables')
    ax.legend(frameon=False, loc='upper right', fontsize=8)
    _estilo_ejes(ax)
    return _guardar(fig, 'biplot.png')


def figura_mapa(puntos, centroides, varianza, nombres):
    fig, ax = plt.subplots(figsize=(7.5, 6))
    _dispersion_por_grupo(ax, puntos)
    for grupo, fila in centroides.iterrows():
        estilo = ESTILO_GRUPO[grupo]
        ax.scatter(fila['CP1'], fila['CP2'], s=150, marker=estilo['marcador'], color=estilo['color'],
                   edgecolors='#0b0b0b', linewidths=1.5, zorder=5)
        dx, dy, ha = POSICION_CENTRO[grupo]
        ax.annotate(f'Centro {grupo}', (fila['CP1'], fila['CP2']), textcoords='offset points',
                    xytext=(dx, dy), fontsize=9, color='#0b0b0b', ha=ha, zorder=6,
                    bbox={'boxstyle': 'round,pad=0.2', 'fc': 'white', 'ec': 'none', 'alpha': 0.85})
    ax.axhline(0, color='#bdbdbd', linewidth=0.8)
    ax.axvline(0, color='#bdbdbd', linewidth=0.8)
    ax.set_xlabel(f"CP1 · {nombres['CP1']} ({varianza.loc[0, 'varianza_explicada']:.1%}): más caro →")
    ax.set_ylabel(f"CP2 · {nombres['CP2']} ({varianza.loc[1, 'varianza_explicada']:.1%}): más detallada →")
    ax.set_title('Mapa de componentes principales por tienda')
    ax.legend(frameon=False, loc='upper right', fontsize=8)
    _estilo_ejes(ax)
    return _guardar(fig, 'mapa_componentes.png')


def _sha256(ruta):
    return hashlib.sha256(Path(ruta).read_bytes()).hexdigest()


def _fmt(valor, decimales=3):
    return f'{valor:,.{decimales}f}'


def _p(valor):
    if valor < 1e-4:
        return 'p < 0.0001'
    return f'p = {valor:.4f}'


def analizar(entrada=ENTRADA):
    oro = pd.read_csv(entrada, dtype=str, keep_default_na=False, na_values=[''])
    matriz, excluidas = mv.construir_matriz(oro)
    x = matriz[mv.VARIABLES].to_numpy()
    cov, corr = mv.covarianzas_correlaciones(matriz[mv.VARIABLES])
    normalidad = mv.mardia(x)
    d2, teoricos = mv.mahalanobis_qq(x)
    normalidad_grupos = {g: mv.mardia(sub[mv.VARIABLES].to_numpy()) for g, sub in matriz.groupby('grupo')}
    resultado_pca = mv.pca(x, mv.VARIABLES)
    cargas, varianza = resultado_pca['cargas'], resultado_pca['varianza']
    nombres = {}
    for componente in cargas.columns:
        nombre, sustento = NOMBRES_COMPONENTE.get(componente, (None, []))
        nombres[componente] = (nombre if nombre and mv.nombre_respaldado(cargas, componente, sustento)
                               else 'sin nombre de negocio')
    puntos = pd.concat([matriz[['identificador', 'producto', 'categoria', 'grupo', 'precio']],
                        resultado_pca['puntajes']], axis=1)
    centroides = puntos.groupby('grupo')[['CP1', 'CP2', 'CP3']].mean()
    caja = mv.box_m(x, matriz['grupo'])
    resultado_manova = mv.manova(matriz, mv.VARIABLES)
    permutacion = mv.pillai_permutacion(x, matriz['grupo'].to_numpy())
    # Sensibilidad: log_surtido es un conteo por tienda y categoría, así que depende de la tienda
    # por construcción. Se repite el MANOVA sin esa variable.
    sin_surtido = [v for v in mv.VARIABLES if v != 'log_surtido']
    sensibilidad = {
        'variables': sin_surtido,
        'manova': mv.manova(matriz, sin_surtido),
        'permutacion': mv.pillai_permutacion(matriz[sin_surtido].to_numpy(), matriz['grupo'].to_numpy()),
    }
    anovas = mv.anovas_separados(matriz, mv.VARIABLES)
    return {
        'oro': oro, 'matriz': matriz, 'excluidas': excluidas, 'cov': cov, 'corr': corr,
        'normalidad': normalidad, 'normalidad_grupos': normalidad_grupos, 'd2': d2, 'teoricos': teoricos,
        'cargas': cargas, 'varianza': varianza, 'nombres': nombres, 'puntos': puntos,
        'centroides': centroides, 'box_m': caja, 'manova': resultado_manova,
        'permutacion': permutacion, 'anovas': anovas, 'sensibilidad': sensibilidad,
    }


def escribir_tablas(r):
    SALIDA.mkdir(parents=True, exist_ok=True)
    r['matriz'].to_csv(SALIDA / 'matriz_multivariada.csv', index=False, float_format='%.6f', lineterminator='\n')
    pd.DataFrame(mv.DICCIONARIO, columns=['variable', 'definicion', 'lectura']).to_csv(
        SALIDA / 'diccionario_variables.csv', index=False, lineterminator='\n')
    r['cov'].to_csv(SALIDA / 'covarianzas.csv', float_format='%.6f', lineterminator='\n')
    r['corr'].to_csv(SALIDA / 'correlaciones.csv', float_format='%.6f', lineterminator='\n')
    r['varianza'].to_csv(SALIDA / 'pca_varianza.csv', index=False, float_format='%.6f', lineterminator='\n')
    r['cargas'].to_csv(SALIDA / 'pca_cargas.csv', float_format='%.6f', lineterminator='\n')
    r['anovas'].to_csv(SALIDA / 'anovas_separados.csv', index=False, float_format='%.6g', lineterminator='\n')
    medias = r['matriz'].groupby('grupo')[mv.VARIABLES].agg(['mean', 'std', 'count'])
    medias.columns = [f'{v}_{e}' for v, e in medias.columns]
    medias.to_csv(SALIDA / 'descriptivos_por_tienda.csv', float_format='%.6f', lineterminator='\n')


def escribir_figuras(r):
    mapa_calor(r['cov'], 'Matriz de covarianzas', 'covarianzas.png', '.2f')
    mapa_calor(r['corr'], 'Matriz de correlaciones (Pearson)', 'correlaciones.png', '.2f')
    figura_qq(r['d2'], r['teoricos'], r['normalidad']['p'])
    figura_sedimentacion(r['varianza'])
    figura_biplot(r['puntos'], r['cargas'], r['varianza'], r['nombres'])
    figura_mapa(r['puntos'], r['centroides'], r['varianza'], r['nombres'])


def resumen_json(r, fecha_corte):
    m = r['manova']
    return {
        'entrada': 'datos/publicado/e3/oro_inventario.csv',
        'sha256_entrada': _sha256(ENTRADA),
        'fecha_corte_datos': fecha_corte,
        'n_unidades': int(len(r['matriz'])),
        'n_por_tienda': {g: int(n) for g, n in r['matriz']['grupo'].value_counts().sort_index().items()},
        'filas_excluidas': r['excluidas'],
        'variables': mv.VARIABLES,
        'mardia': r['normalidad'],
        'mardia_por_tienda': r['normalidad_grupos'],
        'box_m': {k: v for k, v in r['box_m'].items() if k != 'n_por_grupo'},
        'pca_varianza': r['varianza'].to_dict(orient='records'),
        'pca_nombres': r['nombres'],
        'manova': m,
        'pillai_permutacion': r['permutacion'],
        'sensibilidad_sin_log_surtido': r['sensibilidad'],
        'anovas_separados': r['anovas'].to_dict(orient='records'),
        'centroides': r['centroides'].round(6).to_dict(orient='index'),
    }


def escribir_tablero(r, fecha_corte, entrada=ENTRADA, tablero=TABLERO):
    puntos = r['puntos']
    varianza = r['varianza']
    datos = {
        'generado_por': 'scripts/analisis_multivariado_e3.py',
        'sha256_entrada': _sha256(entrada),
        'fecha_corte_datos': fecha_corte,
        'n_unidades': int(len(puntos)),
        'componentes': [
            {'id': c, 'nombre': r['nombres'][c],
             'varianza_explicada': round(float(varianza.loc[i, 'varianza_explicada']), 4)}
            for i, c in enumerate(['CP1', 'CP2'])
        ],
        'varianza_acumulada_2': round(float(varianza.loc[1, 'varianza_acumulada']), 4),
        'grupos': [
            {'nombre': g, 'color': e['color'], 'forma': e['forma'],
             'n': int((puntos['grupo'] == g).sum()),
             'centro': [round(float(r['centroides'].loc[g, 'CP1']), 3),
                        round(float(r['centroides'].loc[g, 'CP2']), 3)],
             'precio_mediano': round(float(puntos.loc[puntos['grupo'] == g, 'precio'].median()), 2)}
            for g, e in ESTILO_GRUPO.items()
        ],
        'manova': {'pillai': round(r['manova']['pillai']['valor'], 4),
                   'p_permutacion': r['permutacion']['p'],
                   'permutaciones': r['permutacion']['permutaciones']},
        'supuestos': {
            'normalidad_rechazada': min(r['normalidad']['asimetria_p'], r['normalidad']['curtosis_p']) < 0.05,
            'covarianzas_rechazadas': None if r['box_m']['p'] is None else r['box_m']['p'] < 0.05,
        },
        'lectura_ejes': {
            'precio_aumenta_x': bool((r['cargas'].loc[['log_precio', 'desv_categoria'], 'CP1'] >= 0.5).all()),
            'detalle_aumenta_y': bool((r['cargas'].loc[['palabras_nombre', 'digitos_nombre'], 'CP2'] >= 0.5).all()),
        },
        'puntos': [
            {'x': round(float(f.CP1), 3), 'y': round(float(f.CP2), 3), 'g': f.grupo,
             'n': mv.limpiar_nombre(f.producto), 'p': round(float(f.precio), 2)}
            for f in puntos.itertuples()
        ],
    }
    tablero.parent.mkdir(parents=True, exist_ok=True)
    tablero.write_text(json.dumps(datos, ensure_ascii=False, indent=1, allow_nan=False) + '\n',
                        encoding='utf-8', newline='\n')


def escribir_documento(r, fecha_corte, comando):
    n = r['normalidad']
    caja = r['box_m']
    m = r['manova']
    perm = r['permutacion']
    var = r['varianza']
    cargas = r['cargas']
    nombres = r['nombres']
    matriz = r['matriz']
    corr = r['corr']
    precios = matriz['precio']
    k = len(mv.VARIABLES)
    tiendas = matriz['grupo'].value_counts().sort_index()
    cent = r['centroides']
    excl = r['excluidas']
    anovas = r['anovas']
    medianas = matriz.groupby('grupo')['precio'].median()
    significativos = int((anovas['p'] < 0.05).sum())
    normal_ok = n['asimetria_p'] >= 0.05 and n['curtosis_p'] >= 0.05
    grupos_normales = [g for g, res in r['normalidad_grupos'].items()
                       if res['asimetria_p'] >= 0.05 and res['curtosis_p'] >= 0.05]
    if normal_ok:
        lectura_normal = 'Los datos son compatibles con normalidad multivariada.'
    elif not grupos_normales:
        lectura_normal = 'Se rechaza la normalidad multivariada, tanto en conjunto como dentro de cada tienda.'
    else:
        lectura_normal = ('Se rechaza la normalidad multivariada en conjunto; dentro de '
                          + ', '.join(grupos_normales) + ' no se rechaza.')
    veredicto_normal = 'Se cumple' if normal_ok and len(grupos_normales) == len(r['normalidad_grupos']) else 'No se cumple'
    caja_ok = caja['p'] is not None and caja['p'] >= 0.05
    sens = r['sensibilidad']
    menor_tienda = matriz['grupo'].value_counts().idxmin()

    def tabla(df, decimales=3):
        cab = '| ' + ' | '.join([''] + list(df.columns)) + ' |'
        sep = '| ' + ' | '.join(['---'] * (len(df.columns) + 1)) + ' |'
        filas = ['| ' + ' | '.join([str(i)] + [_fmt(v, decimales) for v in fila]) + ' |'
                 for i, fila in zip(df.index, df.to_numpy())]
        return '\n'.join([cab, sep] + filas)

    def renombrar(df):
        return df.rename(index=ETIQUETA_VARIABLE, columns=ETIQUETA_VARIABLE)

    cargas_tabla = renombrar(cargas[['CP1', 'CP2', 'CP3']].copy())
    cargas_tabla.columns = [f'{c} · {nombres[c]}' for c in ['CP1', 'CP2', 'CP3']]
    var_tabla = var.set_index('componente')[['valor_propio', 'varianza_explicada', 'varianza_acumulada']]
    var_tabla.columns = ['Valor propio', 'Varianza explicada', 'Acumulada']
    anova_filas = '\n'.join(
        f"| {ETIQUETA_VARIABLE[f.variable]} | {_fmt(f.F, 2)} | {_p(f.p)} |" for f in anovas.itertuples())
    dicc_filas = '\n'.join(f'| `{v}` | {d} | {l} |' for v, d, l in mv.DICCIONARIO)
    tiendas_filas = '\n'.join(
        f'| {g} | {tiendas[g]:,} | ${medianas[g]:,.2f} | {_fmt(cent.loc[g, "CP1"], 2)} | '
        f'{_fmt(cent.loc[g, "CP2"], 2)} | {_fmt(cent.loc[g, "CP3"], 2)} |' for g in tiendas.index)
    grupos_mardia = '\n'.join(
        f"| {g} | {res['n']:,} | {_fmt(res['asimetria_estadistico'], 1)} ({_p(res['asimetria_p'])}) | "
        f"{_fmt(res['curtosis_z'], 2)} ({_p(res['curtosis_p'])}) |"
        for g, res in r['normalidad_grupos'].items())
    corr_max = corr.where(~np.eye(k, dtype=bool)).abs().stack().idxmax()
    baratos = int((precios < 10).sum())
    orden_precio = ', '.join(cent['CP1'].sort_values().index)
    rango_cp1 = float(cent['CP1'].max() - cent['CP1'].min())
    rango_cp2 = float(cent['CP2'].max() - cent['CP2'].min())
    min_cp3 = cent['CP3'].idxmin()
    texto = f"""# Análisis multivariado E3: perfiles de las tiendas de Imdent

> Documento generado por `{comando}`. No se edita a mano: todas las cifras salen del script.
> Datos: `datos/publicado/e3/oro_inventario.csv` (corte al {fecha_corte}, SHA-256 `{_sha256(ENTRADA)[:16]}…`).
> Tablas y figuras en [`multivariado/`](multivariado/).

## Pregunta, unidad y grupos

La pregunta E3 de la [propuesta](../E0/propuesta.md#preguntas-analíticas) compara zonas urbanas de Colima con datos de DENUE. DENUE nunca se integró y la fuente geoespacial de E2 tiene cinco consultorios, de modo que no hay datos para comparar zonas. Con la aprobación del equipo, el análisis usa lo que el observatorio sí mide y que el PDF del proyecto acepta como grupos (tiendas):

- **Unidad de análisis:** una ficha de producto con precio en el catálogo de Imdent, tomada de la capa Oro publicada (última oferta válida por URL).
- **Grupos (MANOVA):** las tres tiendas de Imdent que publican precio. La cuarta tienda configurada (Dentac) no publica ningún precio y no aparece en Oro.
- **Tamaño de muestra:** {len(matriz):,} fichas: {', '.join(f'{g} {tiendas[g]:,}' for g in tiendas.index)}.
- **Filas excluidas:** {excl['catalogo_issste_sin_precio']:,} entradas ISSSTE (la fuente no publica precio) y {excl['otras_fuentes_una_ficha']} ofertas de Tu Universo Dental y Dentalink (una ficha cada una, insuficiente como grupo). Fichas Imdent sin precio válido: {excl['imdent_sin_precio_valido']}.
- **Faltantes:** ninguno en la matriz. Oro solo conserva ofertas con precio; las fichas sin precio quedaron en la cuarentena de Plata y no se imputan aquí.

## Matriz multivariada

El precio de cada ficha no cambió en ninguna de las capturas diarias, por lo que las variables de historial (variación, cambios de precio) son constantes y no se usan. Las cinco variables siguientes salen de la capa Oro:

| Variable | Definición | Lectura de negocio |
| --- | --- | --- |
{dicc_filas}

La capa Oro solo tiene una variable numérica fuerte, el precio. Dos variables derivan de él (`log_precio`, `desv_categoria`), una describe el surtido de la tienda y dos describen el nombre publicado. Las dos últimas son conteos discretos.

Matriz de correlaciones (Pearson), [`correlaciones.csv`](multivariado/correlaciones.csv) y [mapa de calor](multivariado/correlaciones.png); covarianzas en [`covarianzas.csv`](multivariado/covarianzas.csv) y [mapa de calor](multivariado/covarianzas.png):

{tabla(renombrar(corr), 2)}

La correlación más fuerte es entre {ETIQUETA_VARIABLE[corr_max[0]].lower()} y {ETIQUETA_VARIABLE[corr_max[1]].lower()} (r = {corr.loc[corr_max]:.2f}), esperable porque una se calcula a partir de la otra.

## Normalidad multivariada

Prueba de Mardia ([`src/multivariado_e3.py`](../../src/multivariado_e3.py)), con la convención del paquete MVN de R. La implementación se verificó contra un caso publicado: para *Iris setosa* (n = 50, p = 4) reproduce la asimetría 25.664 (p = 0.1772) y la curtosis 1.295 (p = 0.1953) del manual de MVN; la prueba está en [`tests/test_multivariado_e3.py`](../../tests/test_multivariado_e3.py).

| Conjunto | n | Asimetría χ² ({_fmt(n['asimetria_gl'], 0)} gl) | Curtosis z |
| --- | --- | --- | --- |
| Todas las fichas | {n['n']:,} | {_fmt(n['asimetria_estadistico'], 1)} ({_p(n['asimetria_p'])}) | {_fmt(n['curtosis_z'], 2)} ({_p(n['curtosis_p'])}) |
{grupos_mardia}

![Q-Q de distancias de Mahalanobis](multivariado/qq_mahalanobis.png)

**Interpretación.** {lectura_normal} En la gráfica Q-Q las distancias de Mahalanobis se separan de la recta en la cola superior: hay fichas mucho más alejadas del centro de lo que predice una normal de {k} dimensiones. Era previsible: dos variables son conteos discretos y los precios incluyen extremos ({baratos} fichas con precio menor a 10 MXN y un máximo de ${precios.max():,.0f}). **Consecuencia para el MANOVA:** los valores p de Wilks y Pillai suponen normalidad, así que no se toman al pie de la letra. Se reporta además un valor p por permutación de la traza de Pillai, que no supone normalidad, y se da más peso a Pillai, el estadístico más robusto cuando fallan los supuestos.

## Componentes principales

Las variables se estandarizan (media 0, desviación 1) antes de calcular, porque están en escalas distintas; el PCA se hace sobre la matriz de correlaciones. Las cargas son correlaciones entre cada variable y cada componente.

{tabla(var_tabla, 3)}

![Gráfica de sedimentación](multivariado/sedimentacion.png)

Con el criterio de Kaiser (valor propio mayor que 1) se retienen {int((var['valor_propio'] > 1).sum())} componentes; el tercero queda en {var.loc[2, 'valor_propio']:.2f} y se interpreta porque representa una sola variable que los otros dos no cubren. Los dos primeros explican {var.loc[1, 'varianza_acumulada']:.1%} de la varianza y los tres primeros {var.loc[2, 'varianza_acumulada']:.1%}.

{tabla(cargas_tabla, 2)}

- **CP1 · {nombres['CP1']}.** Cargan fuerte el precio ({cargas.loc['log_precio', 'CP1']:.2f}) y el precio frente a su categoría ({cargas.loc['desv_categoria', 'CP1']:.2f}). Un valor alto indica una ficha cara en términos absolutos y también para su tipo de producto.
- **CP2 · {nombres['CP2']}.** Cargan las palabras ({cargas.loc['palabras_nombre', 'CP2']:.2f}) y los dígitos del nombre ({cargas.loc['digitos_nombre', 'CP2']:.2f}). Un valor alto indica una ficha que escribe marca, medida, tono o presentación. El precio carga poco en este componente ({cargas.loc['log_precio', 'CP2']:.2f}), y sus puntajes no están correlacionados con los de CP1 (los componentes son ortogonales); eso no significa que el detalle de la ficha no tenga ninguna relación con el precio.
- **CP3 · {nombres['CP3']}.** Lo forma casi solo el surtido ({cargas.loc['log_surtido', 'CP3']:.2f}): cuántas alternativas de la misma categoría ofrece la tienda.
- CP4 y CP5 no se nombran: juntos explican {1 - var.loc[2, 'varianza_acumulada']:.1%} y sus cargas solo separan variables ya cubiertas.

Cada nombre se comprueba en el script: si alguna variable que lo sustenta carga con |r| < 0.5, el componente se publica como «sin nombre de negocio».

![Biplot](multivariado/biplot.png)

**Lectura del biplot.** Las flechas de precio apuntan a la derecha (CP1) y las del nombre hacia arriba (CP2), casi en ángulo recto: el nivel de precio y el detalle de la ficha son dimensiones independientes en estos datos. El surtido apunta ligeramente a la izquierda en el plano CP1-CP2 porque su peso está en CP3.

## MANOVA: ¿las tiendas tienen perfiles distintos?

Hipótesis nula: el vector de medias de las {k} variables es el mismo en las tres tiendas. Se calculó con `statsmodels` (`MANOVA.from_formula`).

| Estadístico | Valor | F | gl | p |
| --- | --- | --- | --- | --- |
| Lambda de Wilks | {m['wilks']['valor']:.4f} | {m['wilks']['F']:.2f} | {m['wilks']['gl_num']:.0f}, {m['wilks']['gl_den']:.0f} | {_p(m['wilks']['p'])} |
| Traza de Pillai | {m['pillai']['valor']:.4f} | {m['pillai']['F']:.2f} | {m['pillai']['gl_num']:.0f}, {m['pillai']['gl_den']:.0f} | {_p(m['pillai']['p'])} |
| Pillai por permutación ({perm['permutaciones']:,} permutaciones, semilla {perm['semilla']}) | {perm['pillai']:.4f} | — | — | p = {perm['p']:.4f} |

**Supuestos verificados.**

| Supuesto | Resultado | Veredicto |
| --- | --- | --- |
| Normalidad multivariada | {lectura_normal} | {veredicto_normal} |
| Homogeneidad de matrices de covarianza | M de Box = {_fmt(caja['M'], 1)}, χ² = {_fmt(caja['chi2'], 1)}, {caja['gl']:.0f} gl, {_p(caja['p'])} | {'Se cumple' if caja_ok else 'No se cumple'} |
| Tamaño de grupo | {', '.join(f'{g} {tiendas[g]:,}' for g in tiendas.index)}; todos mayores que p = {k} | Se cumple, pero muy desbalanceado |
| Independencia | Cada ficha es una URL distinta; fichas de la misma tienda comparten políticas de precio | Parcial |

La M de Box es sensible a la falta de normalidad y con n grande rechaza diferencias pequeñas, pero aquí el rechazo es claro. Con covarianzas distintas y grupos desbalanceados, Wilks puede ser engañoso; Pillai es el estadístico recomendado y la permutación confirma el resultado sin suponer normalidad.

**Interpretación.** {'Las tres tiendas difieren en su perfil multivariado' if perm['p'] < 0.05 else 'No hay evidencia de que las tiendas difieran en su perfil multivariado'} (Pillai = {m['pillai']['valor']:.3f}; Wilks = {m['wilks']['valor']:.3f}; 1 − Λ = {1 - m['wilks']['valor']:.2f}, una medida aproximada del tamaño del efecto multivariado). Los centros en el espacio de componentes muestran de dónde viene la diferencia:

| Tienda | Fichas | Precio mediano | Centro CP1 (precio) | Centro CP2 (ficha) | Centro CP3 (surtido) |
| --- | --- | --- | --- | --- | --- |
{tiendas_filas}

Ordenadas por su centro en CP1 (precio), de más barata a más cara: {orden_precio}. La distancia entre centros es mayor en CP1 (rango {rango_cp1:.2f}) que en CP2 (rango {rango_cp2:.2f}): la diferencia entre tiendas está sobre todo en el precio y menos en cómo escriben sus fichas. En CP3 el centro más bajo es el de {min_cp3}; esto no es un hallazgo independiente, porque `log_surtido` cuenta fichas por tienda y categoría y una tienda con catálogo chico tiene surtido bajo por construcción. {menor_tienda} tiene {tiendas[menor_tienda]} fichas y su centro es el menos preciso.

**Sensibilidad sin `log_surtido`.** Como esa variable depende de la tienda por construcción y toma el mismo valor en todas las fichas de una celda, el MANOVA se repitió con las otras {len(sens['variables'])} variables: Wilks = {sens['manova']['wilks']['valor']:.4f} (F = {sens['manova']['wilks']['F']:.2f}, {_p(sens['manova']['wilks']['p'])}), Pillai = {sens['manova']['pillai']['valor']:.4f} (F = {sens['manova']['pillai']['F']:.2f}, {_p(sens['manova']['pillai']['p'])}) y Pillai por permutación p = {sens['permutacion']['p']:.4f}. {'La conclusión de que las tiendas difieren se mantiene sin esa variable.' if sens['permutacion']['p'] < 0.05 else 'Sin esa variable la diferencia entre tiendas deja de ser significativa: la conclusión depende del tamaño de catálogo.'}

### Por qué no es lo mismo que correr varios ANOVA separados

Con {k} ANOVA separados, cada uno a α = 0.05, la probabilidad de al menos un falso positivo si ninguna diferencia fuera real sube a 1 − 0.95^{k} = {mv.error_familia(k):.1%} (si las pruebas fueran independientes). El MANOVA hace una sola prueba con un error tipo I de 5 %. Además, los ANOVA ignoran que las respuestas están correlacionadas: aquí el precio y el precio frente a la categoría tienen r = {corr.loc['log_precio', 'desv_categoria']:.2f}, de modo que dos ANOVA «significativos» cuentan casi la misma evidencia dos veces. El MANOVA usa la matriz de covarianzas completa y puede detectar diferencias que solo aparecen en la combinación de variables. Como contraste, los ANOVA separados dan {significativos} de {k} variables con p < 0.05:

| Variable | F | p |
| --- | --- | --- |
{anova_filas}

## El mapa para el cliente

![Mapa de componentes principales](multivariado/mapa_componentes.png)

El mapa está publicado en el tablero público del consultorio, en la ruta `/observatorio` ([`consultorio/app/observatorio/page.tsx`](../../consultorio/app/observatorio/page.tsx)), con los datos de [`mapa-pca.json`](../../consultorio/lib/observatorio/mapa-pca.json) que genera este script.

**Interpretación para el cliente.** Cada punto es un producto de una de tres tiendas en línea. Hacia la derecha están los productos más caros, en pesos y frente a otros de su tipo; hacia arriba, los que describen mejor marca, medida o presentación en su nombre. {cent['CP1'].idxmin()} concentra los productos de menor precio (mediana ${medianas[cent['CP1'].idxmin()]:,.2f}) y {cent['CP1'].idxmax()} los de mayor precio (mediana ${medianas[cent['CP1'].idxmax()]:,.2f}), pero las nubes se traslapan: en cualquier tienda hay productos caros y baratos, y comparar un producto concreto exige revisar marca y presentación. Los dos ejes resumen {var.loc[1, 'varianza_acumulada']:.0%} de la información de las cinco variables; el resto queda fuera del mapa.

## Limitaciones

- Los grupos no son las zonas de Colima que planteó E0, sino tiendas de una plataforma con sede fuera de Colima. El resultado describe esas tiendas, no el mercado local.
- Las categorías son heurísticas por texto; {int((matriz['categoria'] == 'sin_clasificar').sum()):,} de {len(matriz):,} fichas son `sin_clasificar`, y para ellas «precio frente a su categoría» compara contra un conjunto heterogéneo.
- No se verificó que productos de tiendas distintas sean equivalentes; las tiendas no comparten ningún nombre de producto idéntico.
- No hay normalidad multivariada ni homogeneidad de covarianzas; los valores p paramétricos son orientativos y la conclusión se apoya en la permutación.
- {menor_tienda} tiene {tiendas[menor_tienda]} fichas; su centro y su covarianza son poco precisos.
- `log_surtido` se asigna por celda tienda × categoría: depende de la tienda por construcción y las fichas de una misma celda comparten valor. Por eso se reporta el MANOVA sin esa variable.
- Los precios son observaciones de un día, no cotizaciones, y no incluyen envío.

## Reproducción

Desde la raíz del repositorio, con el entorno de [`requirements-e3.txt`](../../requirements-e3.txt):

```powershell
.\\.venv\\Scripts\\python.exe -m scripts.analisis_multivariado_e3
```

Regenera este documento, las tablas y figuras de [`multivariado/`](multivariado/) y el JSON del tablero. La corrida es determinista (la permutación usa semilla fija); [`resultados.json`](multivariado/resultados.json) guarda todas las cifras con más decimales. Las pruebas: `.\\.venv\\Scripts\\python.exe -m unittest tests.test_multivariado_e3`.

## Uso de IA

Claude Code escribió el módulo, el script, las pruebas y la primera versión de este texto a partir de la salida del script. La elección de la unidad de análisis y de los grupos la decidió el equipo; la revisión de la interpretación es del equipo.
"""
    DOCUMENTO.write_text(texto, encoding='utf-8', newline='\n')


def principal(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--solo-tablero', action='store_true', help='Conserva el informe y genera únicamente el mapa')
    parser.add_argument('--entrada', type=Path, help='CSV Oro validado para --solo-tablero')
    parser.add_argument('--tablero', type=Path, help='JSON de salida para --solo-tablero')
    args = parser.parse_args(argv)
    if (args.entrada or args.tablero) and not args.solo_tablero:
        parser.error('--entrada y --tablero requieren --solo-tablero para preservar el informe del corte de E3')
    entrada = args.entrada or ENTRADA
    tablero = args.tablero or TABLERO
    resumen_entrada = entrada.with_name('resumen.json')
    if resumen_entrada.exists() and json.loads(resumen_entrada.read_text(encoding='utf-8')).get('errores_entrada'):
        raise ValueError('La corrida Oro registra errores de entrada')
    with entrada.open(encoding='utf-8-sig', newline='') as archivo:
        violaciones = revisar_oro(csv.DictReader(archivo))
    if violaciones:
        raise ValueError(f'El contrato Oro tiene {len(violaciones)} violaciones. Primera: {violaciones[0]["regla"]}')
    r = analizar(entrada)
    if set(r['matriz']['grupo']) != set(ESTILO_GRUPO):
        raise ValueError('Falta al menos una tienda del diseño E3')
    fechas = pd.to_datetime(r['matriz'].merge(r['oro'][['identificador', 'fecha_utc']], on='identificador')['fecha_utc'],
                            utc=True)
    fecha_corte = fechas.max().date().isoformat()
    escribir_tablero(r, fecha_corte, entrada, tablero)
    if args.solo_tablero:
        print(f"{len(r['matriz'])} unidades; corte {fecha_corte}; tablero {tablero}")
        return
    escribir_tablas(r)
    escribir_figuras(r)
    (SALIDA / 'resultados.json').write_text(
        json.dumps(resumen_json(r, fecha_corte), ensure_ascii=False, indent=2, default=float) + '\n',
        encoding='utf-8', newline='\n')
    escribir_documento(r, fecha_corte, 'python -m scripts.analisis_multivariado_e3')
    print(f"{len(r['matriz'])} unidades; Pillai {r['manova']['pillai']['valor']:.4f}; "
          f"p permutación {r['permutacion']['p']:.4f}; salidas en {SALIDA.name}/")


if __name__ == '__main__':
    principal()
