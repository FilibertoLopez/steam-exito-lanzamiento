
"""Modelos de árboles para predecir la recepción positiva en Steam.

Responsable: Diana.
Tarea: S2-03.
"""

from sklearn.ensemble import (
    RandomForestRegressor,
    HistGradientBoostingRegressor,
)
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline

from steam_exito import config

def construirRandomForest(**params):
    """Construye un bosque aleatorio con los parámetros base.

    Los valores faltantes se imputan dentro del Pipeline
    para evitar utilizar información de validación.
    """
    parametros = config.PARAMS_BASE["rf"].copy()
    parametros.update(params)

    parametros["random_state"] = config.SEMILLA

    return Pipeline([
        (
            "imputacion",
            SimpleImputer(
                strategy="median",
                add_indicator=True,
            ),
        ),
        (
            "modelo",
            RandomForestRegressor(**parametros),
        ),
    ])


def construirGradientBoosting(**params):
    """Construye un modelo de boosting basado en histogramas.

    HistGradientBoostingRegressor admite NaN directamente.
    No se aplica imputación ni escalado adicional.
    """
    parametros = config.PARAMS_BASE["hgb"].copy()
    parametros.update(params)

    parametros["random_state"] = config.SEMILLA
    parametros["early_stopping"] = False

    return Pipeline([
        (
            "modelo",
            HistGradientBoostingRegressor(**parametros),
        ),
    ])
