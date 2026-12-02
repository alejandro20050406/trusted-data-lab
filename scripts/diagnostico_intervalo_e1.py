"""Comprueba la estabilidad de Holt-Winters y su cobertura retrospectiva."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.stats import levene
from statsmodels.tsa.holtwinters import ExponentialSmoothing

from src.series_e1 import PERIODO, cargar_series, diagnostico_residuos, residuos_utiles

BRONCE = Path("datos/bronce/ipc_salud/20261201T222325268087Z")
SALIDA = Path("docs/E4/evidencia/estabilidad-intervalo-e1.json")
SIMULACIONES = 5000
SEMILLA = 2026


def resumir_tramo(residuos):
    return {
        "inicio": residuos.index[0].strftime("%Y-%m"),
        "fin": residuos.index[-1].strftime("%Y-%m"),
        "n": len(residuos),
        "varianza": float(residuos.var()),
    }


def evaluar_origen(entrenamiento, futuro):
    ajuste = ExponentialSmoothing(
        entrenamiento, trend="add", seasonal="mul", seasonal_periods=PERIODO,
        initialization_method="estimated",
    ).fit()
    residuos = residuos_utiles("Holt-Winters", ajuste)
    tercio = len(residuos) // 3
    inicial, final = residuos.iloc[:tercio], residuos.iloc[-tercio:]
    diagnostico = diagnostico_residuos(residuos)
    resultado = {
        "origen": entrenamiento.index[-1].strftime("%Y-%m"),
        "primer_tercio": resumir_tramo(inicial),
        "ultimo_tercio": resumir_tramo(final),
        "razon_varianzas": diagnostico["razon_varianza_final_inicial"],
        "ljung_box_p": [prueba["p_valor"] for prueba in diagnostico["ljung_box"]],
        "arch_p": diagnostico["arch_p_valor"],
        "brown_forsythe_bilateral_exploratorio_p": float(levene(inicial, final, center="median").pvalue),
    }
    if len(futuro):
        sims = ajuste.simulate(
            len(futuro), repetitions=SIMULACIONES, error="add", anchor="end",
            rng=np.random.RandomState(SEMILLA),
        )
        inferior, superior = sims.quantile(.025, axis=1), sims.quantile(.975, axis=1)
        cobertura = (futuro >= inferior) & (futuro <= superior)
        resultado["cobertura"] = {
            "inicio": futuro.index[0].strftime("%Y-%m"),
            "fin": futuro.index[-1].strftime("%Y-%m"),
            "dentro": int(cobertura.sum()),
            "n": len(cobertura),
            "fuera": [mes.strftime("%Y-%m") for mes in futuro.index[~cobertura]],
            "ancho_promedio_puntos_indice": float((superior - inferior).mean()),
        }
    return resultado


def diagnosticar(bronce):
    bronce = Path(bronce)
    serie = cargar_series(bronce)["salud"]
    archivo = bronce / "ipc_mexico_ocde.csv"
    fin = len(serie)
    cortes = range(fin - 3 * PERIODO, fin + 1, PERIODO)
    return {
        "entrada": archivo.as_posix(),
        "sha256_entrada": hashlib.sha256(archivo.read_bytes()).hexdigest(),
        "observaciones": fin,
        "simulaciones_por_origen": SIMULACIONES,
        "semilla": SEMILLA,
        "diagnostico_por_origen": [
            evaluar_origen(serie.iloc[:corte], serie.iloc[corte:corte + PERIODO]) for corte in cortes
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, default=SALIDA)
    args = parser.parse_args()
    resultado = diagnosticar(BRONCE)
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    args.salida.write_text(
        json.dumps(resultado, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8", newline="\n",
    )


if __name__ == "__main__":
    main()
