"""Modelos base para regresión y clasificación.

Responsable: Luis.
Issue: S2-01.
"""

import numpy as np

from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import Pipeline


def baselineMediaTrain(yTrain, nPredicciones):
    """Genera predicciones constantes con la media de entrenamiento.

    Recibe el objetivo de entrenamiento y el número de predicciones.
    Devuelve un arreglo con la media del objetivo.
    También permite calcular la prevalencia en clasificación.
    """

    yTrain = np.asarray(yTrain, dtype=float)

    # verificar que el objetivo de entrenamiento sea válido
    if yTrain.ndim != 1 or yTrain.size == 0:
        raise ValueError("El objetivo debe ser un vector no vacío")

    if not np.isfinite(yTrain).all():
        raise ValueError("El objetivo contiene valores no finitos")

    if nPredicciones < 0:
        raise ValueError("El número de predicciones no puede ser negativo")

    # repetir la media para todas las observaciones
    media = np.mean(yTrain)

    return np.full(nPredicciones, media)


def baselineCohortePrevia(datos, conjunto, clasificacion=False):
    """Genera predicciones utilizando la cohorte previa.

    Recibe un objeto DatosModelo y el conjunto evaluado.
    Utiliza exclusivamente objetivos de conjuntos anteriores.

    Si no existe información del año anterior, utiliza
    el último año anterior disponible.

    Devuelve las predicciones en el orden del conjunto evaluado.
    """

    # determinar los conjuntos permitidos según d-023
    conjuntosPrevios = {
        "train": (),
        "valid": ("train",),
        "test": ("train", "valid")
    }

    if conjunto not in conjuntosPrevios:
        raise ValueError(f"Conjunto inválido: {conjunto}")

    permitidos = conjuntosPrevios[conjunto]

    if not permitidos:
        raise ValueError(
            "No existen conjuntos anteriores a train"
        )

    # separar las observaciones de referencia y evaluación
    referencia = datos.conjunto.isin(permitidos)
    evaluacion = datos.conjunto.eq(conjunto)

    if not referencia.any():
        raise ValueError("No existen observaciones de referencia")

    if not evaluacion.any():
        raise ValueError("El conjunto evaluado no está disponible")

    # seleccionar el objetivo según el tipo de problema
    objetivo = datos.yBueno if clasificacion else datos.y

    objetivoPrevio = objetivo.loc[referencia]
    aniosPrevios = datos.anio.loc[referencia]

    if not np.isfinite(
        objetivoPrevio.to_numpy(dtype=float)
    ).all():
        raise ValueError("El objetivo de referencia no es válido")

    # calcular las medias por año con los datos permitidos
    medias = objetivoPrevio.groupby(aniosPrevios).mean()

    aniosEvaluacion = datos.anio.loc[evaluacion]

    predicciones = {}

    # seleccionar la cohorte previa de cada año evaluado
    for anio in aniosEvaluacion.unique():

        anioAnterior = anio - 1

        if anioAnterior in medias.index:

            predicciones[anio] = medias.loc[anioAnterior]

        else:

            # buscar el último año anterior disponible
            disponibles = medias.index[
                medias.index < anio
            ]

            if len(disponibles) == 0:
                raise ValueError(
                    f"No existe una cohorte previa para {anio}"
                )

            predicciones[anio] = medias.loc[
                disponibles.max()
            ]

    return aniosEvaluacion.map(predicciones).to_numpy(
        dtype=float
    )


def baselineOLS():
    """Construye una regresión lineal sin regularización.

    Devuelve un Pipeline sin ajustar con imputación por mediana,
    indicadores de valores faltantes y estandarización.

    El ajuste debe realizarse exclusivamente con entrenamiento
    durante la etapa de selección de modelos.
    """

    # incorporar el preprocesamiento dentro del modelo
    return Pipeline([
        (
            "imputacion",
            SimpleImputer(
                strategy="median",
                add_indicator=True
            )
        ),
        (
            "escalado",
            StandardScaler()
        ),
        (
            "modelo",
            LinearRegression()
        )
    ])