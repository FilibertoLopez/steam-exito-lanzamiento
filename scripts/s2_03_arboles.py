
"""Evaluación de modelos de árboles para S2-03.

Responsable: Diana.
Entrena únicamente con train y evalúa en train y valid.
Genera una tabla de resultados y una curva de complejidad.
"""

from time import perf_counter

import matplotlib.pyplot as plt
import pandas as pd

from steam_exito import config
from steam_exito.datos_modelo import prepararDatos
from steam_exito.metricas import metricasRegresion
from steam_exito.modelos_arboles import (
    construirRandomForest,
    construirGradientBoosting,
)


def evaluarModelo(nombre, modelo, train, valid):
    """Ajusta un modelo en train y devuelve las métricas de ambos conjuntos."""
    inicio = perf_counter()
    modelo.fit(train.X, train.y)
    tiempoAjuste = perf_counter() - inicio

    resultados = []

    for nombreConjunto, datos in (
        ("train", train),
        ("valid", valid),
    ):
        predicciones = modelo.predict(datos.X)
        metricas = metricasRegresion(datos.y, predicciones)

        resultados.append({
            "modelo": nombre,
            "conjunto": nombreConjunto,
            **metricas,
            "tiempo_ajuste_seg": tiempoAjuste,
        })

    return resultados


def agregarComparacion(tabla, baselines):
    """Calcula la brecha de generalización y compara los baselines."""
    tabla = tabla.copy()

    rmseTrain = (
        tabla.loc[tabla["conjunto"].eq("train")]
        .set_index("modelo")["rmse"]
    )

    tabla["brecha_train_valid"] = tabla.apply(
        lambda fila: (
            fila["rmse"] - rmseTrain.loc[fila["modelo"]]
            if fila["conjunto"] == "valid"
            else 0.0
        ),
        axis=1,
    )

    referencia = (
        baselines.loc[baselines["conjunto"].eq("valid")]
        .set_index("modelo")["rmse"]
    )

    nombresBaselines = (
        "B1_media_train",
        "B2_cohorte_previa",
        "B3_OLS",
    )

    faltantes = [
        nombre
        for nombre in nombresBaselines
        if nombre not in referencia.index
    ]

    if faltantes:
        raise ValueError(
            f"Faltan baselines de validación: {faltantes}"
        )

    tabla["supera_baselines"] = pd.NA

    mascaraValid = tabla["conjunto"].eq("valid")

    tabla.loc[mascaraValid, "supera_baselines"] = (
        tabla.loc[mascaraValid, "rmse"]
        .lt(referencia["B1_media_train"])
        & tabla.loc[mascaraValid, "rmse"]
        .lt(referencia["B2_cohorte_previa"])
    ).to_numpy()

    for nombre in nombresBaselines:
        columna = f"supera_{nombre}"
        tabla[columna] = pd.NA

        tabla.loc[mascaraValid, columna] = (
            tabla.loc[mascaraValid, "rmse"]
            .lt(referencia[nombre])
            .to_numpy()
        )

    return tabla


def generarCurvaComplejidad(train, valid):
    """Grafica el RMSE frente al número de iteraciones de boosting.

    Los valores se derivan del parámetro base. Esta curva
    es diagnóstica (no se seleccionan hiperparámetros aquí).
    """
    iteracionesBase = config.PARAMS_BASE["hgb"]["max_iter"]

    iteraciones = sorted(set([
        max(1, iteracionesBase // 3),
        max(1, 2 * iteracionesBase // 3),
        iteracionesBase,
    ]))

    filas = []

    for nIteraciones in iteraciones:
        modelo = construirGradientBoosting(
            max_iter=nIteraciones
        )

        modelo.fit(train.X, train.y)

        for nombreConjunto, datos in (
            ("train", train),
            ("valid", valid),
        ):
            predicciones = modelo.predict(datos.X)
            metricas = metricasRegresion(datos.y, predicciones)

            filas.append({
                "max_iter": nIteraciones,
                "conjunto": nombreConjunto,
                "rmse": metricas["rmse"],
            })

    curva = pd.DataFrame(filas)

    figura, eje = plt.subplots(figsize=(8, 5))

    for nombreConjunto in ("train", "valid"):
        seleccion = curva.loc[
            curva["conjunto"].eq(nombreConjunto)
        ]

        eje.plot(
            seleccion["max_iter"],
            seleccion["rmse"],
            marker="o",
            label=nombreConjunto,
        )

    eje.set_title(
        "Curva de complejidad: HistGradientBoosting"
    )
    eje.set_xlabel("Número de iteraciones (max_iter)")
    eje.set_ylabel("RMSE")
    eje.grid(alpha=0.3)
    eje.legend()

    figura.tight_layout()

    rutaFigura = (
        config.REPORTS_DIR
        / "figures"
        / "06c_curva_complejidad.png"
    )
    rutaFigura.parent.mkdir(parents=True, exist_ok=True)

    figura.savefig(
        rutaFigura,
        dpi=150,
        bbox_inches="tight",
    )

    plt.close(figura)

    return curva


def main():
    """Ejecuta la comparación reproducible de S2-03."""
    datos = prepararDatos(incluirPrueba=False)

    if datos.conjunto.eq("test").any():
        raise ValueError("No se permite utilizar prueba")

    train = datos.subconjunto("train")
    valid = datos.subconjunto("valid")

    print("Observaciones de train:", len(train.X))
    print("Observaciones de valid:", len(valid.X))
    print("Número de predictores:", train.X.shape[1])

    modelos = {
        "RandomForest": construirRandomForest(),
        "HistGradientBoosting": construirGradientBoosting(),
    }

    resultados = []

    for nombre, modelo in modelos.items():
        print(f"\nEntrenando {nombre}...")

        filas = evaluarModelo(
            nombre, modelo, train, valid
        )
        resultados.extend(filas)

    tabla = pd.DataFrame(resultados)

    rutaBaselines = (
        config.REPORTS_DIR
        / "metrics"
        / "06a_baselines.csv"
    )

    if not rutaBaselines.exists():
        raise FileNotFoundError(
            "Primero ejecuta scripts/s2_01_baselines.py"
        )

    baselines = pd.read_csv(rutaBaselines)

    tabla = agregarComparacion(tabla, baselines)

    
    # Guardamos todas las métricas para el análisis de diagnóstico.
    diagnostico = tabla.copy()

    # El CSV principal conserva el esquema de los baselines.
    columnas = [
        "modelo",
        "conjunto",
        "rmse",
        "mae",
        "sesgo",
    ]

    tabla = diagnostico[columnas].copy()

    rutaMetricas = config.REPORTS_DIR / "metrics"
    rutaMetricas.mkdir(parents=True, exist_ok=True)

    rutaSalida = rutaMetricas / "06c_arboles_validacion.csv"
    rutaDiagnostico = rutaMetricas / "06c_arboles_diagnostico.csv"

    # Tabla principal: compatible con 06a y 06b.
    tabla.to_csv(rutaSalida, index=False)

    # Tabla complementaria: tiempos, brechas y baselines.
    diagnostico.to_csv(rutaDiagnostico, index=False)


    print("\nResultados de los modelos:")
    print(tabla.to_string(index=False))

    print("\nGenerando curva de complejidad...")
    generarCurvaComplejidad(train, valid)

    rutaLineales = (
        rutaMetricas / "06b_lineales_validacion.csv"
    )

    if rutaLineales.exists():
        lineales = pd.read_csv(rutaLineales)

        comparacion = pd.concat(
            [
                baselines[[
                    "modelo", "conjunto", "rmse", "mae", "sesgo"
                ]],
                lineales[[
                    "modelo", "conjunto", "rmse", "mae", "sesgo"
                ]],
                tabla[[
                    "modelo", "conjunto", "rmse", "mae", "sesgo"
                ]],
            ],
            ignore_index=True,
        )

        print("\nComparación con baselines y lineales:")
        print(
            comparacion.loc[
                comparacion["conjunto"].eq("valid")
            ].sort_values("rmse").to_string(index=False)
        )
    else:
        print(
            "\nLa comparación con modelos lineales queda "
            "pendiente hasta recibir 06b."
        )

    print("\nArchivos generados:")
    print(rutaSalida)
    print(
        config.REPORTS_DIR
        / "figures"
        / "06c_curva_complejidad.png"
    )


if __name__ == "__main__":
    main()
