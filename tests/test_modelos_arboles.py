
"""Pruebas de S2-03: modelos de árboles para regresión."""

import numpy as np
import pandas as pd
import pytest
from sklearn.pipeline import Pipeline

from steam_exito import config
from steam_exito.datos_modelo import columnasPredictoras
from steam_exito.modelos_arboles import (
    construirGradientBoosting,
    construirRandomForest,
)
from tests.datos_sinteticos import tablaSintetica


@pytest.fixture
def datosModelado():
    """Genera datos sintéticos y conserva solo train y valid."""
    tabla, particion = tablaSintetica(n=120)
    tabla = tabla.set_index("app_id")
    columnas = columnasPredictoras(tabla)

    train = particion.eq("train")
    valid = particion.eq("valid")

    return (
        tabla.loc[train, columnas],
        tabla.loc[train, "y_pct_pos"],
        tabla.loc[valid, columnas],
        tabla.loc[valid, "y_pct_pos"],
    )


@pytest.mark.parametrize(
    "constructor",
    [construirRandomForest, construirGradientBoosting],
)
def test_constructores_devuelven_pipeline(constructor):
    """Ambos modelos respetan el contrato de scikit-learn."""
    modelo = constructor()

    assert isinstance(modelo, Pipeline)
    assert modelo.named_steps["modelo"].random_state == config.SEMILLA


def test_preprocesamiento_especifico_de_cada_modelo():
    """RF imputa faltantes; HGB los maneja sin imputación."""
    bosque = construirRandomForest()
    boosting = construirGradientBoosting()

    assert "imputacion" in bosque.named_steps
    assert bosque.named_steps["imputacion"].strategy == "median"
    assert bosque.named_steps["imputacion"].add_indicator

    assert "imputacion" not in boosting.named_steps
    assert boosting.named_steps["modelo"].early_stopping is False


@pytest.mark.parametrize(
    "constructor, parametros",
    [
        (construirRandomForest, {"n_estimators": 20}),
        (construirGradientBoosting, {"max_iter": 20}),
    ],
)
def test_entrenamiento_y_prediccion_con_nan(
    constructor, parametros, datosModelado
):
    """Entrena y predice en validación sin utilizar prueba."""
    xTrain, yTrain, xValid, yValid = datosModelado

    assert xTrain.isna().any().any()

    modelo = constructor(**parametros)
    modelo.fit(xTrain, yTrain)

    predicciones = modelo.predict(xValid)

    assert len(predicciones) == len(yValid)
    assert np.isfinite(predicciones).all()


@pytest.mark.parametrize(
    "constructor, parametros",
    [
        (construirRandomForest, {"n_estimators": 20}),
        (construirGradientBoosting, {"max_iter": 20}),
    ],
)
def test_misma_semilla_da_mismo_rmse(
    constructor, parametros, datosModelado
):
    """Dos ajustes independientes producen el mismo RMSE."""
    xTrain, yTrain, xValid, yValid = datosModelado
    resultados = []

    for _ in range(2):
        modelo = constructor(**parametros)
        modelo.fit(xTrain, yTrain)

        predicciones = modelo.predict(xValid)
        rmse = np.sqrt(
            np.mean((yValid.to_numpy() - predicciones) ** 2)
        )
        resultados.append(rmse)

    assert resultados[0] == pytest.approx(resultados[1])


def test_imputacion_se_ajusta_solo_con_train():
    """Validación no debe influir en la mediana aprendida."""
    xTrain = pd.DataFrame({
        "precio_log": [1.0, 2.0, 3.0]
    })
    yTrain = pd.Series([0.5, 0.6, 0.7])

    xValid = pd.DataFrame({
        "precio_log": [10000.0]
    })

    modelo = construirRandomForest(
        n_estimators=10,
        min_samples_leaf=1,
    )
    modelo.fit(xTrain, yTrain)

    assert (
        modelo.named_steps["imputacion"].statistics_[0]
        == pytest.approx(2.0)
    )
    assert np.isfinite(modelo.predict(xValid)).all()
