"""Mide el extractor Imdent sobre un lote Bronce local y genera el análisis E2/E3."""
import argparse
import datetime as dt
import hashlib
from itertools import product
import json
import platform
from pathlib import Path
import random
import statistics
from time import perf_counter

import bs4
from bs4 import BeautifulSoup
import pandas as pd
import scipy
from scipy import stats
import statsmodels
import statsmodels.api as sm
from statsmodels.formula.api import ols
from statsmodels.stats.stattools import durbin_watson

from src import catalogo_imdent as imd
from src.html_recorte import fragmento_articulos

SEMILLA = 4434
LOTE = Path("datos/bronce/imd_catalogo/20261113T041858593172Z/manifiesto.json")
SALIDA = Path("datos/e2/experimento-imdent")
BASE = ("separado", "recorte", "css")
APLICADO = ("filtrado", "recorte", "nativo")


def huella(objeto):
    return hashlib.sha256(
        json.dumps(objeto, sort_keys=True, ensure_ascii=False).encode("utf-8")
    ).hexdigest()


def cargar_lote(ruta):
    manifiesto = json.loads(ruta.read_text(encoding="utf-8-sig"))
    if manifiesto["estado"] != "completa":
        raise ValueError("El lote debe estar completo")
    paginas = []
    for entrada in manifiesto["paginas"]:
        datos = (ruta.parent / entrada["archivo"]).read_bytes()
        if entrada["estado"] != "ok" or hashlib.sha256(datos).hexdigest() != entrada["sha256"]:
            raise ValueError(f"Página sin verificar: {entrada['archivo']}")
        paginas.append((entrada, datos.decode("utf-8")))
    if not paginas:
        raise ValueError("El lote no contiene páginas")
    return paginas


def extraer_candidato(html, base, alcance, selector):
    fragmento = fragmento_articulos(html) if alcance == "recorte" else None
    soup = BeautifulSoup(html if fragmento is None else fragmento, "html.parser")
    tarjetas = (
        soup.select('article[data-view="list"]') if selector == "css"
        else soup.find_all("article", attrs={"data-view": "list"})
    )
    return imd._leer_tarjetas(tarjetas, base)


def leer(html, actual, configuracion):
    metadatos, alcance, selector = configuracion
    if metadatos == "separado":
        total, siguiente = imd.total_anunciado(html), imd.siguiente_pagina(html, actual)
    elif metadatos == "compartido":
        soup = BeautifulSoup(html, "html.parser")
        total, siguiente = imd._total_anunciado(soup), imd._siguiente_pagina(soup, actual)
    else:
        total, siguiente = imd.metadatos_pagina(html, actual)
    return total, siguiente, extraer_candidato(html, actual.split("?", 1)[0], alcance, selector)


def corrida(paginas, configuracion, referencia=None, produccion=False):
    resultados, errores = [], []
    inicio = perf_counter()
    for i, (meta, html) in enumerate(paginas):
        url = meta["url"]
        try:
            if produccion:
                base = url.split("?", 1)[0]
                if configuracion == BASE:
                    tarjetas = extraer_candidato(html, base, "recorte", "css")
                    total, siguiente = imd.total_anunciado(html), imd.siguiente_pagina(html, url)
                else:
                    tarjetas = imd.extraer_listado(html, base)
                    total, siguiente = imd.metadatos_pagina(html, url)
            else:
                total, siguiente, tarjetas = leer(html, url, configuracion)
            resultados.append((i, total, siguiente, tarjetas))
        except (ValueError, TypeError) as exc:
            errores.append((meta["archivo"], f"{type(exc).__name__}: {exc}"))
    segundos = perf_counter() - inicio
    siguiente_esperada = [meta["url"] for meta, _ in paginas[1:]] + [None]
    tarjetas_totales = sum(len(filas) for _, _, _, filas in resultados)
    for i, total, siguiente, filas in resultados:
        meta = paginas[i][0]
        if (len(filas) != meta["productos_detectados"] or siguiente != siguiente_esperada[i]
                or total != tarjetas_totales):
            errores.append((meta["archivo"], "Diferencia de conteo, total o paginación"))
    digest = huella(resultados)
    if referencia and digest != referencia:
        errores.append(("(lote)", "Salida estructurada distinta a la referencia"))
    return {
        "segundos": segundos, "paginas": len(paginas), "tarjetas": tarjetas_totales,
        "paginas_con_error": len({pagina for pagina, _ in errores if pagina != "(lote)"}),
        "errores": len(errores), "detalle_errores": json.dumps(errores, ensure_ascii=False),
        "sha256_salida": digest,
    }


def ejecutar_bloques(paginas, niveles, bloques, rng, referencia, produccion=False):
    filas = []
    for bloque in range(1, bloques + 1):
        orden = list(niveles)
        rng.shuffle(orden)
        for posicion, configuracion in enumerate(orden, start=1):
            metadatos, alcance, selector = configuracion
            datos = corrida(paginas, configuracion, referencia, produccion)
            filas.append(dict(bloque=bloque, orden=posicion, metadatos=metadatos,
                              alcance=alcance, selector=selector, **datos))
        print(f"Bloque {bloque}: {len(orden)} corridas", flush=True)
    return pd.DataFrame(filas)


def escribir_json(ruta, objeto):
    ruta.write_text(json.dumps(objeto, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def medir(lote, salida):
    inicio_utc = dt.datetime.now(dt.timezone.utc)
    salida.mkdir(parents=True, exist_ok=True)
    paginas = cargar_lote(lote)
    rng = random.Random(SEMILLA)
    control = corrida(paginas, BASE)
    if control["errores"]:
        raise ValueError(f"Referencia inválida: {control['detalle_errores']}")
    referencia = control["sha256_salida"]
    factorial = list(product(
        ["separado", "filtrado"], ["completo", "recorte"], ["css", "nativo"]
    ))
    dos_vias = list(product(
        ["separado", "compartido", "filtrado"], ["recorte"], ["css", "nativo"]
    ))
    f23 = ejecutar_bloques(paginas, factorial, 3, rng, referencia)
    f23.to_csv(salida / "corridas_2x2x2.csv", index=False)
    f32 = ejecutar_bloques(paginas, dos_vias, 3, rng, referencia)
    f32.to_csv(salida / "corridas_3x2.csv", index=False)
    grupos = f23.groupby(["metadatos", "alcance", "selector"])
    opciones = grupos.agg(errores=("errores", "sum"), mediana_s=("segundos", "median"))
    elegibles = opciones[opciones.errores == 0].sort_values("mediana_s")
    if elegibles.empty:
        raise ValueError("Ningún tratamiento reprodujo la salida de referencia")
    ganador = tuple(elegibles.index[0])
    confirmacion = ejecutar_bloques(paginas, [ganador], 1, rng, referencia)
    confirmacion.to_csv(salida / "confirmacion.csv", index=False)
    escribir_json(salida / "medicion.json", {
        "fecha_utc_inicio": inicio_utc.isoformat(), "semilla": SEMILLA,
        "python": platform.python_version(), "sistema": platform.platform(),
        "procesador": platform.processor(), "beautifulsoup4": bs4.__version__,
        "pandas": pd.__version__, "scipy": scipy.__version__,
        "statsmodels": statsmodels.__version__, "lote": lote.as_posix(),
        "manifiesto_sha256": hashlib.sha256(lote.read_bytes()).hexdigest(),
        "control": control, "ganador_2x2x2": ganador,
    })


def matrices(salida):
    completo = pd.DataFrame(product((-1, 1), repeat=4), columns=list("ABCD"))
    fraccion = completo[completo.D == completo.A * completo.B * completo.C]
    completo.to_csv(salida / "matriz_teorica_2a4.csv", index=False)
    fraccion.to_csv(salida / "matriz_teorica_2a4_mitad.csv", index=False)


def analizar_diseno(filas, formula, factores, nombre, salida):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if filas.errores.any():
        raise ValueError(f"Revisar las corridas con error antes de ajustar {nombre}")
    modelo = ols(formula, data=filas).fit()
    anova = sm.stats.anova_lm(modelo, typ=2)
    anova.to_csv(salida / f"anova_{nombre}.csv")
    residuos = filas.copy().assign(ajustado=modelo.fittedvalues, residuo=modelo.resid)
    residuos.to_csv(salida / f"residuos_{nombre}.csv", index=False)
    medias = filas.groupby(factores).segundos.agg(["mean", "median", "std", "count"])
    medias.to_csv(salida / f"tratamientos_{nombre}.csv")
    grupos = [grupo for _, grupo in residuos.groupby(factores).residuo]
    normalidad = stats.shapiro(modelo.resid)
    homogeneidad = stats.levene(*grupos, center="median")
    fig, ejes = plt.subplots(1, 3, figsize=(12, 3.5), layout="constrained")
    sm.qqplot(modelo.resid, line="s", ax=ejes[0])
    ejes[0].set(title="Q-Q de residuos", xlabel="Cuantiles teóricos", ylabel="Cuantiles observados")
    ejes[1].scatter(modelo.fittedvalues, modelo.resid)
    ejes[1].axhline(0, color="black", linewidth=0.6)
    ejes[1].set(xlabel="Tiempo ajustado (s)", ylabel="Residuo (s)")
    ejes[2].plot(range(1, len(filas) + 1), modelo.resid, ".-")
    ejes[2].axhline(0, color="black", linewidth=0.6)
    ejes[2].set(xlabel="Corrida ejecutada", ylabel="Residuo (s)")
    fig.savefig(salida / f"diagnostico_{nombre}.png", dpi=135)
    plt.close(fig)
    fig, ejes = plt.subplots(1, 2 if len(factores) == 3 else 1,
                             figsize=(8, 3.5), layout="constrained", squeeze=False)
    paneles = filas.groupby("alcance") if "alcance" in factores else [("recorte fijo", filas)]
    for ax, (alcance, grupo) in zip(ejes[0], paneles):
        for selector, serie in grupo.groupby("selector"):
            media = serie.groupby("metadatos").segundos.mean()
            ax.plot(media.index, media.values, "o-", label=selector)
        ax.set(title=alcance, xlabel="Metadatos", ylabel="Media (s)")
        ax.legend(title="Selector")
    fig.savefig(salida / f"interaccion_{nombre}.png", dpi=135)
    plt.close(fig)
    return {
        "shapiro_w": float(normalidad.statistic), "shapiro_p": float(normalidad.pvalue),
        "levene_residuos_f": float(homogeneidad.statistic),
        "levene_residuos_p": float(homogeneidad.pvalue),
        "durbin_watson_orden": float(durbin_watson(modelo.resid)),
        "r2_ajustado": float(modelo.rsquared_adj), "gl_residuales": int(modelo.df_resid),
    }


def analizar(salida):
    matrices(salida)
    factorial = pd.read_csv(salida / "corridas_2x2x2.csv")
    codigos = {
        "A": factorial.metadatos.map({"separado": -1, "filtrado": 1}),
        "B": factorial.alcance.map({"completo": -1, "recorte": 1}),
        "C": factorial.selector.map({"css": -1, "nativo": 1}),
    }
    signos = pd.DataFrame(codigos)
    efectos = {
        termino: 2 * (factorial.segundos * signos[list(termino)].prod(axis=1)).mean()
        for termino in ("A", "B", "C", "AB", "AC", "BC", "ABC")
    }
    pd.Series(efectos, name="efecto_s").rename_axis("termino").to_csv(salida / "efectos_2x2x2.csv")
    dos_vias = pd.read_csv(salida / "corridas_3x2.csv")
    dos_vias.groupby(["metadatos", "selector"]).segundos.mean().unstack().to_csv(
        salida / "medias_dos_vias.csv"
    )
    escribir_json(salida / "supuestos.json", {
        "2x2x2": analizar_diseno(factorial, "segundos ~ C(bloque) + C(metadatos)*C(alcance)*C(selector)",
                                 ["metadatos", "alcance", "selector"], "2x2x2", salida),
        "3x2": analizar_diseno(dos_vias, "segundos ~ C(bloque) + C(metadatos)*C(selector)",
                               ["metadatos", "selector"], "3x2", salida),
    })


def comparar(lote, salida, destino):
    inicio_utc = dt.datetime.now(dt.timezone.utc)
    medicion = json.loads((salida / "medicion.json").read_text(encoding="utf-8"))
    ganador = tuple(medicion["ganador_2x2x2"])
    manifiesto_sha256 = hashlib.sha256(lote.read_bytes()).hexdigest()
    if manifiesto_sha256 != medicion["manifiesto_sha256"]:
        raise ValueError("El benchmark debe usar el mismo lote del experimento")
    if ganador != APLICADO:
        raise ValueError("La mejor configuración de la medición no coincide con la aplicada a la captura")
    paginas = cargar_lote(lote)
    control = corrida(paginas, BASE)
    if control["errores"] or control["sha256_salida"] != medicion["control"]["sha256_salida"]:
        raise ValueError("La línea base no reproduce la salida verificada en el experimento")
    corridas = ejecutar_bloques(paginas, [BASE, ganador], 5, random.Random(SEMILLA + 1),
                                control["sha256_salida"], produccion=True)
    corridas["version"] = ["antes" if c == BASE else "despues" for c in
                           corridas[["metadatos", "alcance", "selector"]].itertuples(index=False, name=None)]
    destino.mkdir(parents=True, exist_ok=True)
    corridas.to_csv(destino / "corridas.csv", index=False)
    por_version = {}
    for version, grupo in corridas.groupby("version"):
        por_version[version] = {
            "corridas": len(grupo), "segundos_mediana": statistics.median(grupo.segundos),
            "segundos_min": grupo.segundos.min(), "segundos_max": grupo.segundos.max(),
            "errores": int(grupo.errores.sum()), "paginas_por_corrida": int(grupo.paginas.min()),
            "tarjetas_por_corrida": int(grupo.tarjetas.min()),
        }
    antes = por_version["antes"]["segundos_mediana"]
    despues = por_version["despues"]["segundos_mediana"]
    pares = corridas.pivot(index="bloque", columns="version", values="segundos")
    escribir_json(destino / "resultados.json", {
        "fecha_utc_inicio": inicio_utc.isoformat(), "semilla": SEMILLA + 1,
        "sistema": platform.platform(), "python": platform.python_version(),
        "beautifulsoup4": bs4.__version__,
        "lote": lote.as_posix(), "manifiesto_sha256": manifiesto_sha256,
        "sha256_salida": control["sha256_salida"], "salidas_identicas": corridas.sha256_salida.nunique() == 1,
        "configuracion_antes": BASE, "configuracion_despues": ganador,
        **por_version, "cambio_mediana_pct": 100 * (despues - antes) / antes,
        "mediana_diferencia_pareada_s": float((pares.despues - pares.antes).median()),
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("accion", choices=["medir", "analizar", "comparar"])
    parser.add_argument("--lote", type=Path, default=LOTE)
    parser.add_argument("--salida", type=Path, default=SALIDA)
    parser.add_argument("--benchmark", type=Path, default=Path("docs/E3/benchmark-captura"))
    args = parser.parse_args()
    if args.accion == "medir":
        medir(args.lote, args.salida)
    elif args.accion == "analizar":
        analizar(args.salida)
    else:
        comparar(args.lote, args.salida, args.benchmark)


if __name__ == "__main__":
    main()
