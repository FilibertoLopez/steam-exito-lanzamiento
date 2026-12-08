"""Pruebas de los modelos lineales regularizados.

Responsable: Filiberto.
Issue: S2-02.
"""

import numpy as np
import pandas as pd
import pytest

from sklearn.impute import SimpleImputer
from sklearn.linear_model import ElasticNet, Lasso, LogisticRegression, Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from steam_exito import config
from steam_exito.datos_modelo import columnasPredictoras
from steam_exito.modelos_lineales import (
    CONSTRUCTORES as CONSTRUCTORES_POR_NOMBRE,
    coeficientesLineales,
    construirElasticNet,
    construirLasso,
    construirLogistica,
    construirModelo,
    construirRidge,
    elegirHiperparametros,
    evaluarRejillaTemporal,
    grupoDeVariable,
    rejillaHiperparametros
)
from tests.datos_sinteticos import tablaSintetica


CONSTRUCTORES = [
    (construirRidge, Ridge, "ridge"),
    (construirLasso, Lasso, "lasso"),
    (construirElasticNet, ElasticNet, "elasticnet"),
    (construirLogistica, LogisticRegression, "logistica")
]


@pytest.fixture
def datosSinteticos():
    """Devuelve predictores y objetivos sintéticos de train y valid."""

    tabla, particion = tablaSintetica()

    tabla = tabla.set_index("app_id")
    conjunto = particion.reindex(tabla.index)

    columnas = columnasPredictoras(tabla)

    mascaraTrain = conjunto.eq("train")
    mascaraValid = conjunto.eq("valid")

    return {
        "XTrain": tabla.loc[mascaraTrain, columnas],
        "XValid": tabla.loc[mascaraValid, columnas],
        "yTrain": tabla.loc[mascaraTrain, config.OBJETIVO_PRINCIPAL],
        "yBuenoTrain": tabla.loc[
            mascaraTrain,
            config.OBJETIVO_CLASIFICACION
        ]
    }


@pytest.mark.parametrize("constructor, clase, nombre", CONSTRUCTORES)
def testEstructuraPipeline(constructor, clase, nombre):
    """Comprueba los pasos del Pipeline y su orden."""

    modelo = constructor()

    assert isinstance(modelo, Pipeline)
    assert list(modelo.named_steps) == ["imputacion", "escalado", "modelo"]

    imputador = modelo.named_steps["imputacion"]

    assert isinstance(imputador, SimpleImputer)
    assert imputador.strategy == "median"
    assert imputador.add_indicator is True

    assert isinstance(modelo.named_steps["escalado"], StandardScaler)
    assert isinstance(modelo.named_steps["modelo"], clase)


@pytest.mark.parametrize("constructor, clase, nombre", CONSTRUCTORES)
def testParametrosBase(constructor, clase, nombre):
    """Comprueba que se usen config.PARAMS_BASE y config.SEMILLA."""

    estimador = constructor().named_steps["modelo"]
    parametros = estimador.get_params()

    for clave, valor in config.PARAMS_BASE[nombre].items():
        assert parametros[clave] == valor

    assert parametros["random_state"] == config.SEMILLA


def testSobrescribirParametros():
    """Comprueba que los parámetros recibidos sustituyan a los base."""

    ridge = construirRidge(alpha=10.0).named_steps["modelo"]
    elastic = construirElasticNet(alpha=0.01, l1_ratio=0.9).named_steps["modelo"]
    logistica = construirLogistica(C=0.1).named_steps["modelo"]

    assert ridge.alpha == 10.0
    assert elastic.alpha == 0.01
    assert elastic.l1_ratio == 0.9
    assert logistica.C == 0.1
    assert logistica.max_iter == config.PARAMS_BASE["logistica"]["max_iter"]


def testNoModificaConfig():
    """Comprueba que construir un modelo no altere config.PARAMS_BASE."""

    antes = {clave: dict(valor) for clave, valor in config.PARAMS_BASE.items()}

    construirLasso(alpha=0.1)
    construirElasticNet(l1_ratio=0.1)

    assert config.PARAMS_BASE == antes


def testParametroInvalido():
    """Comprueba que un parámetro desconocido falle al construir."""

    with pytest.raises(TypeError):
        construirRidge(parametroInexistente=1)


@pytest.mark.parametrize(
    "constructor",
    [construirRidge, construirLasso, construirElasticNet]
)
def testRegresionDatosSinteticos(constructor, datosSinteticos):
    """Comprueba que los modelos de regresión ajusten y predigan."""

    modelo = constructor()
    modelo.fit(datosSinteticos["XTrain"], datosSinteticos["yTrain"])

    predicciones = modelo.predict(datosSinteticos["XValid"])

    assert len(predicciones) == len(datosSinteticos["XValid"])
    assert np.isfinite(predicciones).all()


def testLogisticaDatosSinteticos(datosSinteticos):
    """Comprueba que la logística devuelva probabilidades válidas."""

    modelo = construirLogistica()
    modelo.fit(datosSinteticos["XTrain"], datosSinteticos["yBuenoTrain"])

    probabilidades = modelo.predict_proba(datosSinteticos["XValid"])[:, 1]

    assert len(probabilidades) == len(datosSinteticos["XValid"])
    assert ((probabilidades >= 0) & (probabilidades <= 1)).all()


@pytest.mark.parametrize(
    "constructor",
    [construirRidge, construirLasso, construirElasticNet]
)
def testEscaladorSinFuga(constructor, datosSinteticos):
    """Comprueba que el escalador aprenda solo de train (criterio S2-02).

    La media del escalador debe coincidir con la media de las
    columnas de train ya imputadas, y no con la de train + valid.
    """

    XTrain = datosSinteticos["XTrain"]
    XValid = datosSinteticos["XValid"]

    modelo = constructor()
    modelo.fit(XTrain, datosSinteticos["yTrain"])

    imputador = modelo.named_steps["imputacion"]
    escalador = modelo.named_steps["escalado"]

    # reconstruir lo que el escalador vio: train imputado
    trainImputado = imputador.transform(XTrain)

    np.testing.assert_allclose(escalador.mean_, trainImputado.mean(axis=0))

    # las medianas del imputador también deben ser las de train
    np.testing.assert_allclose(
        imputador.statistics_,
        XTrain.median().to_numpy(),
        equal_nan=True
    )

    # con valid incluido, las medias cambiarían
    todoImputado = imputador.transform(pd.concat([XTrain, XValid]))

    assert not np.allclose(escalador.mean_, todoImputado.mean(axis=0))


def testRejillaLogistica():
    """Comprueba que la rejilla de C salga de config e incluya el valor base."""

    rejilla = rejillaHiperparametros("logistica")

    assert [params["C"] for params in rejilla] == list(config.CS_LOGISTICA)
    assert config.PARAMS_BASE["logistica"]["C"] in config.CS_LOGISTICA
    assert all(c > 0 for c in config.CS_LOGISTICA)
    assert len(set(config.CS_LOGISTICA)) == len(config.CS_LOGISTICA)


@pytest.mark.parametrize(
    "nombre, tamanio",
    [
        ("ridge", len(config.ALPHAS_RIDGE)),
        ("lasso", len(config.ALPHAS_LASSO)),
        ("elasticnet", len(config.ALPHAS_LASSO) * len(config.L1_RATIOS)),
        ("logistica", len(config.CS_LOGISTICA))
    ]
)
def testTamanioRejillas(nombre, tamanio):
    """Comprueba el número de combinaciones de cada rejilla."""

    rejilla = rejillaHiperparametros(nombre)

    assert len(rejilla) == tamanio
    assert len({tuple(sorted(params.items())) for params in rejilla}) == tamanio


@pytest.mark.parametrize("nombre", list(CONSTRUCTORES_POR_NOMBRE))
def testRejillaConstruible(nombre):
    """Comprueba que cada combinación de la rejilla construya un modelo."""

    for params in rejillaHiperparametros(nombre):

        estimador = construirModelo(nombre, **params).named_steps["modelo"]

        for clave, valor in params.items():
            assert estimador.get_params()[clave] == valor


def testLogisticaRejillaDatosSinteticos(datosSinteticos):
    """Comprueba que todos los C de la rejilla ajusten sin errores."""

    for params in rejillaHiperparametros("logistica"):

        modelo = construirLogistica(**params)
        modelo.fit(datosSinteticos["XTrain"], datosSinteticos["yBuenoTrain"])

        probabilidades = modelo.predict_proba(datosSinteticos["XValid"])[:, 1]

        assert np.isfinite(probabilidades).all()


def testModeloDesconocido():
    """Comprueba que un nombre de modelo inválido falle."""

    with pytest.raises(ValueError):
        construirModelo("svm")

    with pytest.raises(ValueError):
        rejillaHiperparametros("svm")


# ---------------------------------------------------------------------------
# Validación cruzada temporal, elección y coeficientes
# ---------------------------------------------------------------------------

@pytest.fixture
def trainSintetico():
    """Devuelve X, y, yBueno y fechas sintéticas de train."""

    tabla, particion = tablaSintetica()

    tabla = tabla.set_index("app_id")
    conjunto = particion.reindex(tabla.index)
    tabla = tabla.loc[conjunto.eq("train")].sort_values("release_date")

    return {
        "X": tabla[columnasPredictoras(tabla)],
        "y": tabla[config.OBJETIVO_PRINCIPAL],
        "yBueno": tabla[config.OBJETIVO_CLASIFICACION],
        "fechas": tabla["release_date"]
    }


@pytest.mark.parametrize("nombre", ["ridge", "lasso", "logistica"])
def testRejillaTemporalEstructura(nombre, trainSintetico):
    """La bitácora trae una fila por combinación y un valor por fold."""

    objetivo = trainSintetico["yBueno" if nombre == "logistica" else "y"]

    tabla = evaluarRejillaTemporal(
        nombre,
        trainSintetico["X"],
        objetivo,
        trainSintetico["fechas"],
        nSplits=3
    )

    assert len(tabla) == len(rejillaHiperparametros(nombre))
    assert [f"fold_{k}" for k in (1, 2, 3)] == [
        columna for columna in tabla.columns if columna.startswith("fold_")
    ]
    assert tabla["criterio"].eq("auc" if nombre == "logistica" else "rmse").all()
    assert np.isfinite(tabla["media"]).all()
    assert np.allclose(
        tabla["error_estandar"],
        tabla["desviacion"] / np.sqrt(3)
    )


def testRejillaTemporalReproducible(trainSintetico):
    """Dos corridas con los mismos datos dan la misma bitácora."""

    argumentos = (
        "elasticnet",
        trainSintetico["X"],
        trainSintetico["y"],
        trainSintetico["fechas"]
    )

    pd.testing.assert_frame_equal(
        evaluarRejillaTemporal(*argumentos, nSplits=3),
        evaluarRejillaTemporal(*argumentos, nSplits=3)
    )


def testRejillaTemporalLongitudes(trainSintetico):
    """Falla si X, y y fechas no están alineadas."""

    with pytest.raises(ValueError):
        evaluarRejillaTemporal(
            "ridge",
            trainSintetico["X"],
            trainSintetico["y"].iloc[:-1],
            trainSintetico["fechas"]
        )


def testElegirHiperparametros():
    """RMSE elige la media mínima y AUC la máxima."""

    regresion = pd.DataFrame({
        "params": ['{"alpha": 1}', '{"alpha": 10}', '{"alpha": 100}'],
        "media": [0.20, 0.10, 0.15],
        "criterio": "rmse"
    })

    clasificacion = pd.DataFrame({
        "params": ['{"C": 0.1}', '{"C": 1}'],
        "media": [0.70, 0.65],
        "criterio": "auc"
    })

    assert elegirHiperparametros(regresion) == {"alpha": 10}
    assert elegirHiperparametros(clasificacion) == {"C": 0.1}


def testElegirHiperparametrosCriteriosMezclados():
    """Falla si la bitácora mezcla criterios."""

    tabla = pd.DataFrame({
        "params": ['{"alpha": 1}', '{"C": 1}'],
        "media": [0.1, 0.7],
        "criterio": ["rmse", "auc"]
    })

    with pytest.raises(ValueError):
        elegirHiperparametros(tabla)


def testGrupoDeVariable():
    """Asigna grupos por prefijo, también a los indicadores de ausencia."""

    assert grupoDeVariable("precio_log") == "precio"
    assert grupoDeVariable("missingindicator_dev_pct_pos_previo") == "desarrollador"
    assert grupoDeVariable("sin_prefijo") == "otro"


def testCoeficientesLineales(datosSinteticos):
    """Un coeficiente por columna de salida del imputador, con indicadores."""

    X = datosSinteticos["XTrain"].copy()
    X.iloc[:10, 0] = np.nan

    modelo = construirLasso(alpha=0.01)
    modelo.fit(X, datosSinteticos["yTrain"])

    tabla = coeficientesLineales(modelo, X.columns)

    nombres = modelo.named_steps["imputacion"].get_feature_names_out(list(X.columns))

    assert list(tabla["variable"]) == list(nombres)
    assert tabla["es_indicador"].sum() >= 1
    assert tabla["sobrevive"].equals(tabla["coeficiente"].ne(0))
    assert not tabla["grupo"].eq("otro").any()
