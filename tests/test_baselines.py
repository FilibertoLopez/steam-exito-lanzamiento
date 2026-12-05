"""Pruebas de los modelos base de regresión y clasificación.

Responsable: Luis.
Issue: S2-01.
"""

import numpy as np
import pandas as pd
import pytest

from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import Pipeline

from steam_exito.baselines import (
    baselineMediaTrain,
    baselineCohortePrevia,
    baselineOLS
)

from steam_exito.datos_modelo import DatosModelo
from tests.datos_sinteticos import tablaSintetica


@pytest.fixture
def datosCohortes():
    """Genera cohortes pequeñas con resultados conocidos."""

    indice = pd.Index(
        range(1, 8),
        name="app_id"
    )

    fechas = pd.Series(
        pd.to_datetime([
            "2018-01-01",
            "2019-01-01",
            "2019-06-01",
            "2020-01-01",
            "2022-01-01",
            "2023-01-01",
            "2024-01-01"
        ]),
        index=indice,
        name="release_date"
    )

    return DatosModelo(
        X=pd.DataFrame(
            {"precio_log": np.arange(7, dtype=float)},
            index=indice
        ),
        y=pd.Series(
            [0.2, 0.6, 0.8, 0.4, 0.9, 0.1, 0.3],
            index=indice,
            name="y_pct_pos"
        ),
        yBueno=pd.Series(
            [0, 1, 0, 0, 1, 1, 0],
            index=indice,
            name="y_bueno"
        ),
        conjunto=pd.Series(
            [
                "train",
                "train",
                "train",
                "valid",
                "valid",
                "test",
                "test"
            ],
            index=indice,
            name="conjunto"
        ),
        fechas=fechas,
        anio=fechas.dt.year.rename("anio")
    )


def testBaselineMediaTrain():
    """Comprueba que el baseline predice la media de train."""

    yTrain = np.array([0.7, 0.8, 0.9])

    predicciones = baselineMediaTrain(yTrain, 5)

    np.testing.assert_allclose(
        predicciones,
        np.full(5, 0.8)
    )


def testBaselinePrevalencia():
    """Comprueba la prevalencia constante en clasificación."""

    yTrain = np.array([0, 0, 1, 0])

    predicciones = baselineMediaTrain(yTrain, 3)

    np.testing.assert_allclose(
        predicciones,
        np.full(3, 0.25)
    )


@pytest.mark.parametrize(
    "objetivo",
    [
        [],
        [0.5, np.nan],
        [0.5, np.inf]
    ]
)
def testMediaObjetivoInvalido(objetivo):
    """Comprueba que se rechacen objetivos inválidos."""

    with pytest.raises(ValueError):
        baselineMediaTrain(objetivo, 5)


def testNumeroPrediccionesInvalido():
    """Comprueba que no se acepten cantidades negativas."""

    with pytest.raises(ValueError):
        baselineMediaTrain([0.5, 0.8], -1)


def testCohortePreviaValid(datosCohortes):
    """Comprueba que valid utilice únicamente datos de train."""

    predicciones = baselineCohortePrevia(
        datosCohortes,
        conjunto="valid"
    )

    # utilizar la media de 2019 para ambos años evaluados
    np.testing.assert_allclose(
        predicciones,
        [0.7, 0.7]
    )


def testCohortePreviaTest(datosCohortes):
    """Comprueba que test utilice únicamente train y valid."""

    predicciones = baselineCohortePrevia(
        datosCohortes,
        conjunto="test"
    )

    # utilizar 2022 como última cohorte disponible
    np.testing.assert_allclose(
        predicciones,
        [0.9, 0.9]
    )


def testCohortePreviaClasificacion(datosCohortes):
    """Comprueba la prevalencia de la cohorte anterior."""

    predicciones = baselineCohortePrevia(
        datosCohortes,
        conjunto="valid",
        clasificacion=True
    )

    np.testing.assert_allclose(
        predicciones,
        [0.5, 0.5]
    )


@pytest.mark.parametrize(
    "conjunto, clasificacion",
    [
        ("valid", False),
        ("valid", True),
        ("test", False),
        ("test", True)
    ]
)
def testCohorteSinLeakage(
    datosCohortes,
    conjunto,
    clasificacion
):
    """Comprueba que los objetivos evaluados no alteren B2."""

    prediccionesOriginales = baselineCohortePrevia(
        datosCohortes,
        conjunto=conjunto,
        clasificacion=clasificacion
    )

    # identificar los conjuntos cuyos objetivos están prohibidos
    if conjunto == "valid":
        mascara = datosCohortes.conjunto.isin(
            ("valid", "test")
        )
    else:
        mascara = datosCohortes.conjunto.eq("test")

    # modificar los objetivos que el baseline no debe consultar
    datosCohortes.y.loc[mascara] = (
        1 - datosCohortes.y.loc[mascara]
    )

    datosCohortes.yBueno.loc[mascara] = (
        1 - datosCohortes.yBueno.loc[mascara]
    )

    prediccionesModificadas = baselineCohortePrevia(
        datosCohortes,
        conjunto=conjunto,
        clasificacion=clasificacion
    )

    np.testing.assert_allclose(
        prediccionesOriginales,
        prediccionesModificadas
    )


def testCohorteSinReferencia(datosCohortes):
    """Comprueba que no se utilice train como su propia referencia."""

    with pytest.raises(
        ValueError,
        match="No existen conjuntos anteriores"
    ):
        baselineCohortePrevia(
            datosCohortes,
            conjunto="train"
        )


def testEstructuraOLS():
    """Comprueba la estructura del pipeline de regresión lineal."""

    modelo = baselineOLS()

    assert isinstance(modelo, Pipeline)

    assert isinstance(
        modelo.named_steps["imputacion"],
        SimpleImputer
    )

    assert isinstance(
        modelo.named_steps["escalado"],
        StandardScaler
    )

    assert isinstance(
        modelo.named_steps["modelo"],
        LinearRegression
    )

    assert (
        modelo.named_steps["imputacion"].strategy
        == "median"
    )

    assert (
        modelo.named_steps["imputacion"].add_indicator
        is True
    )


def testOLSDatosSinteticos():
    """Comprueba que OLS entrene y prediga con datos sintéticos."""

    tabla, particion = tablaSintetica()

    tabla = tabla.set_index("app_id")

    # seleccionar exclusivamente variables predictoras
    prefijos = (
        "precio_",
        "fecha_",
        "ficha_",
        "gen_",
        "cat_",
        "idi_",
        "dev_",
        "pub_"
    )

    columnas = [
        columna for columna in tabla.columns
        if columna.startswith(prefijos)
    ]

    conjunto = particion.reindex(tabla.index)

    mascaraTrain = conjunto.eq("train")
    mascaraValid = conjunto.eq("valid")

    XTrain = tabla.loc[mascaraTrain, columnas]
    yTrain = tabla.loc[mascaraTrain, "y_pct_pos"]

    XValid = tabla.loc[mascaraValid, columnas]

    # comprobar que existen valores faltantes en entrenamiento
    assert XTrain.isna().any().any()

    # ajustar el pipeline exclusivamente con train
    modelo = baselineOLS()

    modelo.fit(XTrain, yTrain)

    predicciones = modelo.predict(XValid)

    assert len(predicciones) == 60
    assert np.isfinite(predicciones).all()


def testImputacionSinLeakage():
    """Comprueba que la imputación aprenda únicamente de train."""

    XTrain = pd.DataFrame({
        "variable": [1.0, 3.0, np.nan, 5.0]
    })

    yTrain = np.array([0.2, 0.4, 0.3, 0.6])

    XValid = pd.DataFrame({
        "variable": [100.0, 200.0, np.nan]
    })

    modelo = baselineOLS()

    modelo.fit(XTrain, yTrain)

    # verificar la mediana aprendida con entrenamiento
    estadisticasAntes = (
        modelo.named_steps["imputacion"]
        .statistics_.copy()
    )

    np.testing.assert_allclose(
        estadisticasAntes,
        [3.0]
    )

    modelo.predict(XValid)

    # comprobar que valid no modifique la mediana aprendida
    estadisticasDespues = (
        modelo.named_steps["imputacion"]
        .statistics_
    )

    np.testing.assert_allclose(
        estadisticasAntes,
        estadisticasDespues
    )