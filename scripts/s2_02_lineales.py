"""Modelos lineales regularizados del Sprint 2 (S2-02).

Responsable: Filiberto.
Issue: S2-02 (#48).

Uso, desde la raíz del repositorio:

    python scripts/s2_02_lineales.py

Pasos:
1. Carga train y valid con prepararDatos(incluirPrueba=False) (D-024).
2. Para Ridge, Lasso, ElasticNet y la logística recorre la rejilla de
   config con validación cruzada temporal dentro de train y elige los
   hiperparámetros.
3. Reajusta cada modelo con todo train y lo evalúa en train y valid.
4. Compara contra B1, B2 y B3 de S2-01 y guarda tablas, coeficientes,
   predicciones de validación y la figura de la curva de alpha.

Archivos generados:
    reports/metrics/06b_lineales_validacion.csv
    reports/metrics/06b_lineales_clasificacion.csv
    reports/metrics/06b_lineales_cv.csv
    reports/metrics/06b_lasso_coeficientes.csv
    reports/metrics/06b_predicciones_valid.csv
    reports/figures/06b_lineales_alpha.png
"""

import json
import time

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

from steam_exito import config
from steam_exito.ajuste import marcarSuperaBaselines, tablaValidacion
from steam_exito.baselines import (
    baselineCohortePrevia,
    baselineMediaTrain,
    baselineOLS
)
from steam_exito.datos_modelo import prepararDatos
from steam_exito.metricas import (
    metricasClasificacion,
    metricasRegresion,
    umbralF1
)
from steam_exito.modelos_lineales import (
    coeficientesLineales,
    construirModelo,
    elegirHiperparametros,
    evaluarRejillaTemporal
)


MODELOS_REGRESION = ("ridge", "lasso", "elasticnet")
BASELINES = ("B1_media_train", "B2_cohorte_previa", "B3_OLS")


def resultadosBaselines(datos, train, valid):
    """Recalcula B1, B2 y B3 de S2-01 con la misma muestra.

    Devuelve las filas de métricas y las predicciones de validación de
    B3 (OLS), que es candidato en la regla de selección.
    """

    filas = []

    predicciones = {
        "B1_media_train": {
            "train": baselineMediaTrain(train.y, len(train.X)),
            "valid": baselineMediaTrain(train.y, len(valid.X))
        },
        "B2_cohorte_previa": {
            "train": None,
            "valid": baselineCohortePrevia(datos, conjunto="valid")
        }
    }

    ols = baselineOLS()
    ols.fit(train.X, train.y)

    predicciones["B3_OLS"] = {
        "train": ols.predict(train.X),
        "valid": ols.predict(valid.X)
    }

    for nombre, porConjunto in predicciones.items():
        for conjunto, subconjunto in (("train", train), ("valid", valid)):
            if porConjunto[conjunto] is None:
                continue
            filas.append({
                "modelo": nombre,
                "conjunto": conjunto,
                "hiperparametros": "",
                **metricasRegresion(subconjunto.y, porConjunto[conjunto])
            })

    return filas, pd.Series(predicciones["B3_OLS"]["valid"], index=valid.y.index)


def ajustarRegresion(nombreModelo, train, valid):
    """Elige hiperparámetros con CV temporal, reajusta y evalúa."""

    bitacora = evaluarRejillaTemporal(
        nombreModelo,
        train.X,
        train.y,
        train.fechas
    )

    params = elegirHiperparametros(bitacora)

    modelo = construirModelo(nombreModelo, **params)
    modelo.fit(train.X, train.y)

    filas = []

    for conjunto, subconjunto in (("train", train), ("valid", valid)):
        filas.append({
            "modelo": nombreModelo,
            "conjunto": conjunto,
            "hiperparametros": json.dumps(params, sort_keys=True),
            **metricasRegresion(subconjunto.y, modelo.predict(subconjunto.X))
        })

    prediccionValid = pd.Series(modelo.predict(valid.X), index=valid.y.index)

    return filas, bitacora, modelo, prediccionValid


def ajustarLogistica(train, valid):
    """Elige C con CV temporal (AUC), reajusta y fija el umbral en valid."""

    bitacora = evaluarRejillaTemporal(
        "logistica",
        train.X,
        train.yBueno,
        train.fechas
    )

    params = elegirHiperparametros(bitacora)

    modelo = construirModelo("logistica", **params)
    modelo.fit(train.X, train.yBueno)

    probabilidad = {
        "train": modelo.predict_proba(train.X)[:, 1],
        "valid": modelo.predict_proba(valid.X)[:, 1]
    }

    # umbral elegido solo en validación (D-028)
    umbral = umbralF1(valid.yBueno, probabilidad["valid"])

    filas = []

    for conjunto, subconjunto in (("train", train), ("valid", valid)):
        metricas = metricasClasificacion(
            subconjunto.yBueno,
            probabilidad[conjunto],
            umbral
        )
        metricas["umbral"] = umbral
        filas.append({
            "modelo": "logistica",
            "conjunto": conjunto,
            **metricas,
            "hiperparametros": json.dumps(params, sort_keys=True)
        })

    tabla = pd.DataFrame(filas)[[
        "modelo", "conjunto", "auc", "precision", "recall",
        "umbral", "prevalencia", "hiperparametros"
    ]]

    return tabla, bitacora


def tablaRegresion(filas):
    """Arma la tabla 06b con brecha y comparación contra baselines."""

    resultados = pd.DataFrame(filas)

    resumen = marcarSuperaBaselines(tablaValidacion(resultados))

    rmseB3 = resumen.loc[resumen["modelo"].eq("B3_OLS"), "rmse"].iloc[0]
    brechaB3 = resumen.loc[resumen["modelo"].eq("B3_OLS"), "brecha"].iloc[0]

    resumen["supera_b3"] = resumen["rmse"].lt(rmseB3) & resumen["modelo"].isin(MODELOS_REGRESION)
    resumen["brecha_vs_b3"] = resumen["brecha"] - brechaB3

    tabla = resultados.merge(
        resumen[["modelo", "brecha", "brecha_vs_b3", "supera_baselines", "supera_b3"]],
        on="modelo",
        how="left"
    )

    # la tabla 06b solo trae los modelos lineales; los baselines están en 06a
    tabla = tabla.loc[tabla["modelo"].isin(MODELOS_REGRESION)]

    return tabla[[
        "modelo", "conjunto", "rmse", "mae", "sesgo", "hiperparametros",
        "brecha", "brecha_vs_b3", "supera_baselines", "supera_b3"
    ]].reset_index(drop=True)


def tablaCoeficientes(modelos, columnas):
    """Une los coeficientes de Lasso y ElasticNet en una sola tabla."""

    lasso = coeficientesLineales(modelos["lasso"], columnas)
    elastic = coeficientesLineales(modelos["elasticnet"], columnas)

    tabla = lasso.rename(columns={
        "coeficiente": "coef_lasso",
        "sobrevive": "sobrevive_lasso"
    }).merge(
        elastic[["variable", "coeficiente", "sobrevive"]].rename(columns={
            "coeficiente": "coef_elasticnet",
            "sobrevive": "sobrevive_elasticnet"
        }),
        on="variable",
        how="outer"
    )

    # ordenar por magnitud del coeficiente de Lasso y luego de ElasticNet
    tabla = tabla.sort_values(
        ["coef_lasso", "coef_elasticnet"],
        ascending=False,
        key=lambda serie: serie.abs(),
        kind="stable"
    )

    return tabla.reset_index(drop=True)


def guardarCurvaAlpha(bitacoras, rutaFigura):
    """Grafica el RMSE medio de la CV temporal contra alpha."""

    fig, ax = plt.subplots(figsize=(9, 5))

    for nombre, etiqueta in (("ridge", "Ridge"), ("lasso", "Lasso")):
        tabla = bitacoras[nombre].sort_values("alpha")
        ax.errorbar(
            tabla["alpha"], tabla["media"], yerr=tabla["error_estandar"],
            marker="o", capsize=3, label=etiqueta
        )

    # ElasticNet con el l1_ratio elegido
    elastic = bitacoras["elasticnet"]
    l1Elegido = elegirHiperparametros(elastic)["l1_ratio"]
    tabla = elastic.loc[elastic["l1_ratio"].eq(l1Elegido)].sort_values("alpha")
    ax.errorbar(
        tabla["alpha"], tabla["media"], yerr=tabla["error_estandar"],
        marker="s", capsize=3, label=f"ElasticNet (l1_ratio = {l1Elegido})"
    )

    ax.set_xscale("log")
    ax.set_xlabel("alpha (escala logarítmica)")
    ax.set_ylabel("RMSE medio de la CV temporal en train")
    ax.set_title("RMSE de validación cruzada temporal según la regularización")
    ax.legend()
    ax.grid(alpha=0.3)

    fig.tight_layout()
    fig.savefig(rutaFigura, dpi=150, bbox_inches="tight")
    plt.close(fig)


def main():
    """Corre S2-02 de punta a punta y guarda los resultados."""

    inicio = time.perf_counter()

    datos = prepararDatos(incluirPrueba=False)

    if datos.conjunto.eq("test").any():
        raise ValueError("No se permite usar el conjunto de prueba")

    train = datos.subconjunto("train")
    valid = datos.subconjunto("valid")

    print("Predictores:", datos.X.shape[1])
    print(datos.conjunto.value_counts().to_string())

    filas, prediccionB3 = resultadosBaselines(datos, train, valid)

    bitacoras = {}
    modelos = {}
    predicciones = {"B3_OLS": prediccionB3}

    for nombre in MODELOS_REGRESION:
        filasModelo, bitacora, modelo, prediccion = ajustarRegresion(nombre, train, valid)
        filas.extend(filasModelo)
        bitacoras[nombre] = bitacora
        modelos[nombre] = modelo
        predicciones[nombre] = prediccion
        print(f"{nombre}: {elegirHiperparametros(bitacora)}")

    clasificacion, bitacoras["logistica"] = ajustarLogistica(train, valid)
    print(f"logistica: {elegirHiperparametros(bitacoras['logistica'])}")

    duracion = time.perf_counter() - inicio

    regresion = tablaRegresion(filas)
    coeficientes = tablaCoeficientes(modelos, list(datos.X.columns))
    bitacora = pd.concat(bitacoras.values(), ignore_index=True)

    tablaPredicciones = pd.concat(
        [
            pd.DataFrame({
                "app_id": serie.index,
                "modelo": nombre,
                "prediccion": serie.to_numpy()
            })
            for nombre, serie in predicciones.items()
        ],
        ignore_index=True
    )

    rutaMetricas = config.REPORTS_DIR / "metrics"
    rutaFiguras = config.REPORTS_DIR / "figures"
    rutaMetricas.mkdir(parents=True, exist_ok=True)
    rutaFiguras.mkdir(parents=True, exist_ok=True)

    archivos = {
        "06b_lineales_validacion.csv": regresion,
        "06b_lineales_clasificacion.csv": clasificacion,
        "06b_lineales_cv.csv": bitacora,
        "06b_lasso_coeficientes.csv": coeficientes,
        "06b_predicciones_valid.csv": tablaPredicciones
    }

    for nombreArchivo, tabla in archivos.items():
        tabla.to_csv(rutaMetricas / nombreArchivo, index=False)

    guardarCurvaAlpha(bitacoras, rutaFiguras / "06b_lineales_alpha.png")

    print("\nRegresión:")
    print(regresion.to_string(index=False))
    print("\nClasificación:")
    print(clasificacion.to_string(index=False))
    print(
        "\nVariables que sobreviven: "
        f"Lasso {int(coeficientes['sobrevive_lasso'].sum())}, "
        f"ElasticNet {int(coeficientes['sobrevive_elasticnet'].sum())} "
        f"de {len(coeficientes)}"
    )
    print(f"\nTiempo de ajuste y evaluación: {duracion:.1f} s")

    for nombreArchivo in archivos:
        print(rutaMetricas / nombreArchivo)
    print(rutaFiguras / "06b_lineales_alpha.png")


if __name__ == "__main__":
    main()
