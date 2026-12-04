"""Ejecución reproducible de los modelos base del Sprint 2.

Responsable: Luis.
Issue: S2-01.
"""

import numpy as np

import matplotlib.pyplot as plt

from steam_exito import config

from steam_exito.datos_modelo import prepararDatos

from steam_exito.baselines import (
    baselineMediaTrain,
    baselineCohortePrevia,
    baselineOLS
)

from steam_exito.metricas import (
    metricasRegresion,
    metricasClasificacion,
    umbralF1,
    tablaResultados
)


def generarResultados(datos):
    """Evalúa los baselines de regresión y clasificación.

    Recibe los datos de modelado sin el conjunto de prueba.
    Devuelve dos tablas de resultados para train y valid.
    Los umbrales de clasificación se calculan en validación.
    """

    # verificar que el conjunto de prueba esté excluido
    if datos.conjunto.eq("test").any():
        raise ValueError("No se permite utilizar el conjunto de prueba")

    # recuperar los conjuntos de entrenamiento y validación
    train = datos.subconjunto("train")
    valid = datos.subconjunto("valid")

    filasRegresion = []
    filasClasificacion = []

    # calcular las predicciones de la media de entrenamiento
    predB1Train = baselineMediaTrain(
        train.y,
        len(train.X)
    )

    predB1Valid = baselineMediaTrain(
        train.y,
        len(valid.X)
    )

    # calcular las predicciones de la cohorte previa
    predB2Valid = baselineCohortePrevia(
        datos,
        conjunto="valid"
    )

    # ajustar la regresión lineal exclusivamente con train
    modeloOLS = baselineOLS()

    modeloOLS.fit(
        train.X,
        train.y
    )

    predB3Train = modeloOLS.predict(train.X)
    predB3Valid = modeloOLS.predict(valid.X)

    # reunir las predicciones de los modelos de regresión
    modelosRegresion = {
        "B1_media_train": {
            "train": predB1Train,
            "valid": predB1Valid
        },
        "B2_cohorte_previa": {
            "train": None,
            "valid": predB2Valid
        },
        "B3_OLS": {
            "train": predB3Train,
            "valid": predB3Valid
        }
    }

    conjuntos = {
        "train": train,
        "valid": valid
    }

    # calcular las métricas de regresión
    for nombre, predicciones in modelosRegresion.items():

        for conjunto, subconjunto in conjuntos.items():

            prediccion = predicciones[conjunto]

            if prediccion is None:

                metricas = {
                    "rmse": np.nan,
                    "mae": np.nan,
                    "sesgo": np.nan
                }

            else:

                metricas = metricasRegresion(
                    subconjunto.y,
                    prediccion
                )

            filasRegresion.append({
                "modelo": nombre,
                "conjunto": conjunto,
                **metricas
            })

    # calcular la prevalencia constante de entrenamiento
    probPrevalenciaTrain = baselineMediaTrain(
        train.yBueno,
        len(train.X)
    )

    probPrevalenciaValid = baselineMediaTrain(
        train.yBueno,
        len(valid.X)
    )

    # calcular la prevalencia de la cohorte previa
    probCohorteValid = baselineCohortePrevia(
        datos,
        conjunto="valid",
        clasificacion=True
    )

    # reunir las probabilidades de clasificación
    modelosClasificacion = {
        "prevalencia_constante": {
            "train": probPrevalenciaTrain,
            "valid": probPrevalenciaValid
        },
        "prevalencia_cohorte_previa": {
            "train": None,
            "valid": probCohorteValid
        }
    }

    # seleccionar el umbral exclusivamente en validación
    for nombre, probabilidades in modelosClasificacion.items():

        umbral = umbralF1(
            valid.yBueno,
            probabilidades["valid"]
        )

        # evaluar ambos conjuntos con el mismo umbral
        for conjunto, subconjunto in conjuntos.items():

            probabilidad = probabilidades[conjunto]

            if probabilidad is None:

                metricas = {
                    "auc": np.nan,
                    "precision": np.nan,
                    "recall": np.nan,
                    "umbral": np.nan,
                    "prevalencia": subconjunto.yBueno.mean()
                }

            else:

                metricas = metricasClasificacion(
                    subconjunto.yBueno,
                    probabilidad,
                    umbral
                )

                metricas["umbral"] = umbral

            filasClasificacion.append({
                "modelo": nombre,
                "conjunto": conjunto,
                **metricas
            })

    # construir las tablas con las columnas acordadas
    regresion = tablaResultados(filasRegresion)

    regresion = regresion[[
        "modelo",
        "conjunto",
        "rmse",
        "mae",
        "sesgo"
    ]]

    clasificacion = tablaResultados(filasClasificacion)

    clasificacion = clasificacion[[
        "modelo",
        "conjunto",
        "auc",
        "precision",
        "recall",
        "umbral",
        "prevalencia"
    ]]

    return regresion, clasificacion


def verificarAceptacion(datos, regresion):
    """Verifica los criterios de aceptación de S2-01.

    Comprueba la media de entrenamiento y el sesgo de B1
    en validación con la tolerancia acordada.
    """

    # recuperar la media de entrenamiento
    train = datos.subconjunto("train")
    mediaTrain = train.y.mean()

    # recuperar el sesgo de b1 en validación
    mascara = (
        regresion["modelo"].eq("B1_media_train")
        & regresion["conjunto"].eq("valid")
    )

    sesgoValid = regresion.loc[
        mascara,
        "sesgo"
    ].iloc[0]

    # aplicar los criterios de aceptación del issue
    tolerancia = 0.002

    if abs(mediaTrain - 0.764) > tolerancia:
        raise ValueError(
            f"Media de train fuera de tolerancia: {mediaTrain:.6f}"
        )

    if abs(sesgoValid - 0.051) > tolerancia:
        raise ValueError(
            f"Sesgo de valid fuera de tolerancia: {sesgoValid:.6f}"
        )

    return mediaTrain, sesgoValid


def guardarFiguras(regresion, clasificacion):
    """Genera y guarda las figuras de los baselines en validación.

    Recibe las tablas de resultados de regresión y clasificación.
    Guarda las comparaciones de RMSE, sesgo y AUC en reports/figures.
    No utiliza resultados del conjunto de prueba.
    """

    # preparar la carpeta de figuras
    rutaFiguras = config.REPORTS_DIR / "figures"

    rutaFiguras.mkdir(
        parents=True,
        exist_ok=True
    )

    # seleccionar los resultados de validación
    regresionValid = regresion.loc[
        regresion["conjunto"].eq("valid")
    ].copy()

    clasificacionValid = clasificacion.loc[
        clasificacion["conjunto"].eq("valid")
    ].copy()

    # asignar nombres para facilitar la lectura
    nombresRegresion = {
        "B1_media_train": "B1 - Media de train",
        "B2_cohorte_previa": "B2 - Cohorte previa",
        "B3_OLS": "B3 - OLS"
    }

    nombresClasificacion = {
        "prevalencia_constante": "Prevalencia constante",
        "prevalencia_cohorte_previa": "Cohorte previa"
    }

    regresionValid["etiqueta"] = (
        regresionValid["modelo"].map(nombresRegresion)
    )

    clasificacionValid["etiqueta"] = (
        clasificacionValid["modelo"].map(nombresClasificacion)
    )

    # generar la comparación de rmse
    fig, ax = plt.subplots(figsize=(9, 5))

    barras = ax.bar(
        regresionValid["etiqueta"],
        regresionValid["rmse"],
        color="steelblue"
    )

    ax.bar_label(barras, fmt="%.4f", padding=3)

    ax.set_title("RMSE de los baselines en validación")
    ax.set_ylabel("RMSE")
    ax.set_xlabel("Modelo")
    ax.set_ylim(0, regresionValid["rmse"].max() * 1.15)

    fig.tight_layout()

    fig.savefig(
        rutaFiguras / "06a_baselines_rmse.png",
        dpi=150,
        bbox_inches="tight"
    )

    plt.close(fig)

    # generar la comparación de sesgo
    fig, ax = plt.subplots(figsize=(9, 5))

    barras = ax.bar(
        regresionValid["etiqueta"],
        regresionValid["sesgo"],
        color="steelblue"
    )

    ax.bar_label(barras, fmt="%.4f", padding=3)

    ax.axhline(0, color="black", linestyle="--")

    ax.set_title("Sesgo de los baselines en validación")
    ax.set_ylabel("Sesgo")
    ax.set_xlabel("Modelo")
    ax.margins(y=0.15)

    fig.tight_layout()

    fig.savefig(
        rutaFiguras / "06a_baselines_sesgo.png",
        dpi=150,
        bbox_inches="tight"
    )

    plt.close(fig)

    # generar la comparación de auc
    fig, ax = plt.subplots(figsize=(9, 5))

    barras = ax.bar(
        clasificacionValid["etiqueta"],
        clasificacionValid["auc"],
        color="steelblue"
    )

    ax.bar_label(barras, fmt="%.4f", padding=3)

    ax.axhline(
        0.5,
        color="black",
        linestyle="--",
        label="Referencia sin discriminación"
    )

    ax.set_title("AUC de los baselines en validación")
    ax.set_ylabel("AUC-ROC")
    ax.set_xlabel("Modelo")
    ax.set_ylim(0, 1)

    ax.legend()

    fig.tight_layout()

    fig.savefig(
        rutaFiguras / "06a_baselines_auc.png",
        dpi=150,
        bbox_inches="tight"
    )

    plt.close(fig)


def main():
    """Ejecuta los baselines y guarda los resultados del Sprint 2."""

    # cargar exclusivamente los conjuntos permitidos
    datos = prepararDatos(
        incluirPrueba=False
    )

    print("Dimensiones de los predictores:", datos.X.shape)

    print("\nDistribución de los conjuntos:")
    print(datos.conjunto.value_counts())

    # calcular los resultados de los modelos base
    regresion, clasificacion = generarResultados(datos)

    # comprobar los criterios de aceptación
    mediaTrain, sesgoValid = verificarAceptacion(
        datos,
        regresion
    )

    print("\nValidación de criterios de aceptación:")
    print(f"Media de train: {mediaTrain:.6f}")
    print(f"Sesgo de B1 en valid: {sesgoValid:.6f}")

    # preparar la carpeta de resultados
    rutaMetricas = config.REPORTS_DIR / "metrics"

    rutaMetricas.mkdir(
        parents=True,
        exist_ok=True
    )

    # guardar los resultados reproducibles
    rutaRegresion = rutaMetricas / "06a_baselines.csv"

    rutaClasificacion = (
        rutaMetricas
        / "06a_baselines_clasificacion.csv"
    )

    regresion.to_csv(
        rutaRegresion,
        index=False
    )

    clasificacion.to_csv(
        rutaClasificacion,
        index=False
    )

    # generar las figuras reproducibles
    guardarFiguras(regresion, clasificacion)

    print("\nResultados de regresión:")
    print(regresion.to_string(index=False))

    print("\nResultados de clasificación:")
    print(clasificacion.to_string(index=False))

    print("\nArchivos generados:")
    print(rutaRegresion)
    print(rutaClasificacion)
    print(config.REPORTS_DIR / "figures" / "06a_baselines_rmse.png")
    print(config.REPORTS_DIR / "figures" / "06a_baselines_sesgo.png")
    print(config.REPORTS_DIR / "figures" / "06a_baselines_auc.png")


if __name__ == "__main__":
    main()