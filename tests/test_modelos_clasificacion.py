"""Pruebas de S2-09: clasificación de y_bueno.

Responsable: Alejandra. Usan tests/datos_sinteticos.py, nunca el parquet.
"""

import numpy as np
import pandas as pd
import pytest
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.pipeline import Pipeline

from steam_exito import config
from steam_exito.datos_modelo import DatosModelo, columnasPredictoras
from steam_exito.metricas import umbralF1
from steam_exito import modelos_clasificacion as mc
from tests.datos_sinteticos import tablaSintetica

PARAMS_RAPIDOS = {"rf": {"n_estimators": 20}, "hgb": {"max_iter": 30}, "logistica": {}}


def _datosSinteticos(n=600):
    """Arma un DatosModelo como prepararDatos(incluirPrueba=False)."""

    tabla, particion = tablaSintetica(n=n)
    tabla = tabla.set_index("app_id").sort_values("release_date", kind="stable")
    conjunto = particion.reindex(tabla.index)
    mascara = conjunto.isin(("train", "valid"))
    tabla, conjunto = tabla.loc[mascara], conjunto.loc[mascara]
    fechas = pd.to_datetime(tabla["release_date"])

    return DatosModelo(
        X=tabla[columnasPredictoras(tabla)],
        y=tabla[config.OBJETIVO_PRINCIPAL],
        yBueno=tabla[config.OBJETIVO_CLASIFICACION],
        conjunto=conjunto,
        fechas=fechas,
        anio=fechas.dt.year.rename("anio"),
    )


@pytest.fixture(scope="module")
def datos():
    return _datosSinteticos()


@pytest.fixture(scope="module")
def trainValid(datos):
    return datos.subconjunto("train"), datos.subconjunto("valid")


# ---------- constructores ----------

def testConstructoresDevuelvenPipelineConSemilla():
    bosque = mc.construirRandomForestClasif()
    boosting = mc.construirGradientBoostingClasif()

    assert isinstance(bosque, Pipeline) and isinstance(boosting, Pipeline)
    assert isinstance(bosque.named_steps["modelo"], RandomForestClassifier)
    assert isinstance(boosting.named_steps["modelo"], HistGradientBoostingClassifier)
    assert bosque.named_steps["modelo"].random_state == config.SEMILLA
    assert boosting.named_steps["modelo"].random_state == config.SEMILLA


def testPreprocesamientoDentroDelPipeline():
    bosque = mc.construirRandomForestClasif()
    assert bosque.named_steps["imputacion"].strategy == "median"
    assert bosque.named_steps["imputacion"].add_indicator
    assert mc.construirGradientBoostingClasif().named_steps["modelo"].early_stopping is False


def testParametrosBaseYSobrescritura():
    bosque = mc.construirRandomForestClasif(n_estimators=7)
    assert bosque.named_steps["modelo"].n_estimators == 7
    assert (mc.construirRandomForestClasif().named_steps["modelo"].min_samples_leaf
            == config.PARAMS_BASE["rf"]["min_samples_leaf"])
    # no modifica config.PARAMS_BASE
    assert config.PARAMS_BASE["rf"]["n_estimators"] != 7


def testConstruirClasificadorDesconocido():
    with pytest.raises(ValueError):
        mc.construirClasificador("svm")


def testExigeLosTresClasificadores():
    """Los tres clasificadores de S2-09 están siempre disponibles, en orden de simplicidad."""
    assert list(mc.constructoresDisponibles()) == ["logistica", "rf", "hgb"]
    assert list(mc.ORDEN_SIMPLICIDAD) == ["logistica", "rf", "hgb"]


def testLogistica(trainValid):
    modelo = mc.construirClasificador("logistica")
    assert "escalado" in modelo.named_steps and "imputacion" in modelo.named_steps
    assert modelo.named_steps["modelo"].random_state == config.SEMILLA
    train, valid = trainValid
    filas, p = mc.evaluarClasificador("logistica", modelo, train, valid)
    assert ((p >= 0) & (p <= 1)).all()


# ---------- umbral solo con validación ----------

def testUmbralValidacionIgualAUmbralF1(trainValid):
    _, valid = trainValid
    p = np.linspace(0, 1, len(valid.yBueno))
    assert mc.umbralValidacion(valid.yBueno, p, valid.conjunto) == umbralF1(valid.yBueno, p)
    assert mc.umbralValidacion(valid.yBueno, p, "valid") == umbralF1(valid.yBueno, p)


@pytest.mark.parametrize("etiqueta", ["test", "train"])
def testUmbralNoAceptaPruebaNiTrain(etiqueta):
    y = np.array([0, 1, 0, 1])
    p = np.array([0.1, 0.9, 0.2, 0.8])
    with pytest.raises(ValueError):
        mc.umbralValidacion(y, p, etiqueta)


def testUmbralNoAceptaFilasMezcladasConPrueba():
    y = np.array([0, 1, 0, 1])
    p = np.array([0.1, 0.9, 0.2, 0.8])
    with pytest.raises(ValueError, match="prueba"):
        mc.umbralValidacion(y, p, pd.Series(["valid", "valid", "test", "valid"]))


def testUmbralLongitudInconsistente():
    with pytest.raises(ValueError):
        mc.umbralValidacion(np.array([0, 1]), np.array([0.2, 0.8]), pd.Series(["valid"]))


# ---------- evaluación ----------

@pytest.mark.parametrize("nombre", ["rf", "hgb"])
def testEvaluarClasificador(nombre, trainValid):
    train, valid = trainValid
    assert train.X.isna().any().any()   # hay NaN que el Pipeline maneja

    filas, pValid = mc.evaluarClasificador(
        nombre, mc.construirClasificador(nombre, **PARAMS_RAPIDOS[nombre]), train, valid)

    tabla = pd.DataFrame(filas)
    assert set(mc.COLUMNAS_RESULTADOS) <= set(tabla.columns)
    assert list(tabla["conjunto"]) == ["train", "valid"]
    assert tabla["umbral"].nunique() == 1   # mismo umbral (el de validación) en ambos
    assert len(pValid) == len(valid.X)
    assert tabla["auc"].between(0, 1).all()


def testSenalSinteticaAucMayorQueAzar(trainValid):
    train, valid = trainValid
    filas, _ = mc.evaluarClasificador(
        "hgb", mc.construirClasificador("hgb", **PARAMS_RAPIDOS["hgb"]), train, valid)
    assert filas[1]["auc"] > 0.5


def testDeterminismo(trainValid):
    train, valid = trainValid
    aucs = [
        mc.evaluarClasificador("rf", mc.construirClasificador("rf", **PARAMS_RAPIDOS["rf"]),
                               train, valid)[0][1]["auc"]
        for _ in range(2)
    ]
    assert aucs[0] == aucs[1]


def testEvaluarRechazaPrueba(datos, trainValid):
    train, valid = trainValid
    validConPrueba = DatosModelo(
        X=valid.X, y=valid.y, yBueno=valid.yBueno,
        conjunto=valid.conjunto.where(valid.conjunto.index != valid.conjunto.index[0], "test"),
        fechas=valid.fechas, anio=valid.anio)
    with pytest.raises(ValueError, match="prueba"):
        mc.evaluarClasificador("hgb", mc.construirClasificador("hgb"), train, validConPrueba)


# ---------- error estándar y regla de selección ----------

def testErrorEstandarAucReproducible():
    rng = np.random.default_rng(config.SEMILLA)
    y = rng.integers(0, 2, 300)
    probs = {"a": y * 0.6 + rng.random(300) * 0.4, "b": rng.random(300)}
    t1 = mc.errorEstandarAuc(y, probs, 50)
    t2 = mc.errorEstandarAuc(y, probs, 50)
    pd.testing.assert_frame_equal(t1, t2)
    assert t1.loc["a", "dif_mejor"] == 0 and t1.loc["a", "ee_dif"] == 0
    assert (t1["ee_auc"] > 0).all()


def testEleccionGanadorClaro():
    tabla = pd.DataFrame({"auc": [0.60, 0.70, 0.75], "ee_dif": [0.01, 0.01, 0.0]},
                         index=pd.Index(["logistica", "rf", "hgb"], name="modelo"))
    assert mc.elegirClasificador(tabla, [0.5, 0.51]) == "hgb"


def testEleccionEmpateGanaElMasSimple():
    tabla = pd.DataFrame({"auc": [0.70, 0.74, 0.75], "ee_dif": [0.02, 0.02, 0.0]},
                         index=pd.Index(["logistica", "rf", "hgb"], name="modelo"))
    assert mc.elegirClasificador(tabla, [0.5]) == "rf"


def testEleccionExigeSuperarBaselines():
    tabla = pd.DataFrame({"auc": [0.52, 0.55], "ee_dif": [0.05, 0.0]},
                         index=pd.Index(["logistica", "rf"], name="modelo"))
    # la logística empata pero no supera la cohorte previa (0.53): gana rf
    assert mc.elegirClasificador(tabla, [0.5, 0.53]) == "rf"
    with pytest.raises(ValueError):
        mc.elegirClasificador(tabla, [0.5, 0.60])


def testConfirmarAjuste():
    assert mc.confirmarAjuste(0.70, 0.73, 0.01)
    assert not mc.confirmarAjuste(0.70, 0.705, 0.01)


# ---------- búsqueda reducida ----------

def testEspacioBusqueda():
    espacio = mc.espacioBusquedaClasif("hgb")
    assert set(espacio) == {f"modelo__{p}" for p in config.ESPACIO_BUSQUEDA["hgb"]}
    assert hasattr(espacio["modelo__learning_rate"], "rvs")   # ("log", a, b)
    assert mc._distribucion(("int", 1, 3)).rvs(random_state=0) in (1, 2, 3)
    with pytest.raises(ValueError):
        mc.espacioBusquedaClasif("svm")


def testBuscarHiperparametros(trainValid):
    train, _ = trainValid
    mejores, bitacora = mc.buscarHiperparametrosClasif("hgb", train, nIter=2)
    assert set(mejores) == set(config.ESPACIO_BUSQUEDA["hgb"])
    assert len(bitacora) == 2   # todas las combinaciones, no solo la ganadora
    assert {"auc_cv_media", "auc_cv_desv", "tiempo_ajuste_seg"} <= set(bitacora.columns)
    otra, _ = mc.buscarHiperparametrosClasif("hgb", train, nIter=2)
    assert mejores == otra


def testBuscarRechazaValidacionYPrueba(datos):
    with pytest.raises(ValueError):
        mc.buscarHiperparametrosClasif("hgb", datos, nIter=1)   # trae valid
