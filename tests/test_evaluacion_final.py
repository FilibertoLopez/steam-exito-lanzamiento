"""Pruebas de la evaluación final (S2-07) con datos sintéticos.

Responsable: Alejandra. Issue #53.
Ninguna prueba lee el parquet real ni abre la partición de prueba real:
todo sale de tests/datos_sinteticos.tablaSintetica.
"""

import importlib.util
import json

import numpy as np
import pandas as pd
import pytest

from steam_exito import config
from steam_exito import datos_modelo
from steam_exito import evaluacion_final as ef
from steam_exito.baselines import baselineCohortePrevia
from steam_exito.metricas import metricasRegresion

from tests.datos_sinteticos import tablaSintetica


N_SINTETICOS = 800
HGB_RAPIDO = {"max_iter": 30}
CONSTANTES_S207 = {
    "B1_PRUEBA_ESPERADO": {"rmse": 0.150, "sesgo": 0.067},
    "TOLERANCIA_B1": 0.002,
    "NIVEL_CONFIANZA": 0.95,
    "N_BINS_CALIBRACION": 10,
}


@pytest.fixture
def constantes(monkeypatch):
    """Agrega las constantes propuestas para config.py si aún no existen."""

    for nombre, valor in CONSTANTES_S207.items():
        if not hasattr(config, nombre):
            monkeypatch.setattr(config, nombre, valor, raising=False)


@pytest.fixture
def datosCompletos(monkeypatch):
    """DatosModelo sintético con train, valid y test (solo en pruebas)."""

    tabla, particion = tablaSintetica(n=N_SINTETICOS)
    monkeypatch.setattr(datos_modelo, "cargarTablaModelo", lambda: tabla.copy())
    monkeypatch.setattr(datos_modelo, "cargarParticion", lambda: particion.copy())

    return datos_modelo.prepararDatos(incluirPrueba=True)


def argumentosValidos(**cambios):
    """Argumentos de verificarPrerrequisitos que pasan la lista."""

    argumentos = {
        "etiquetas": ["v0.1", ef.ETIQUETA_CANDIDATO],
        "candidatoEnHistoria": True,
        "estadoGit": "",
        "existeMarca": False,
        "paramsCandidato": {"modelo": "hgb", "params": {}},
        "paramsClasificador": {"modelo": "hgb", "params": {}, "umbral": 0.25},
        "gruposFinales": ("precio", "desarrollador"),
        "constantesFaltantes": (),
    }
    argumentos.update(cambios)
    return argumentos


# ---------------------------------------------------------------------------
# Lista de verificación
# ---------------------------------------------------------------------------

def testVerificacionPasa():
    assert ef.verificarPrerrequisitos(**argumentosValidos()) == []


@pytest.mark.parametrize("cambios, texto", [
    ({"etiquetas": ["v0.1"]}, "candidato-v1"),
    ({"candidatoEnHistoria": False}, "historia de HEAD"),
    ({"estadoGit": " M src/steam_exito/config.py"}, "no está limpio"),
    ({"existeMarca": True}, "YA se ejecutó"),
    ({"paramsCandidato": {"modelo": None, "params": {}}}, "PARAMS_CANDIDATO"),
    ({"paramsCandidato": {"modelo": "xgboost", "params": {}}}, "desconocido"),
    ({"paramsClasificador": {"modelo": None, "params": {}, "umbral": 0.3}}, "PARAMS_CLASIFICADOR['modelo']"),
    ({"paramsClasificador": {"modelo": "hgb", "params": {}, "umbral": None}}, "umbral"),
    ({"paramsClasificador": {"modelo": "hgb", "params": {}, "umbral": 1.5}}, "umbral"),
    ({"gruposFinales": None}, "GRUPOS_FINALES"),
    ({"gruposFinales": ("precio", "inventado")}, "desconocidos"),
    ({"constantesFaltantes": ("NIVEL_CONFIANZA",)}, "NIVEL_CONFIANZA"),
])
def testVerificacionFalla(cambios, texto):
    problemas = ef.verificarPrerrequisitos(**argumentosValidos(**cambios))
    assert len(problemas) == 1
    assert texto in problemas[0]


# ---------------------------------------------------------------------------
# Modelos congelados y columnas
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("nombre", [ef.B3, "ridge", "lasso", "elasticnet", "rf", "hgb"])
def testConstruirRegresor(nombre):
    modelo = ef.construirRegresor(nombre)
    assert hasattr(modelo, "fit") and hasattr(modelo, "predict")


def testConstruirRegresorDesconocido():
    with pytest.raises(ValueError):
        ef.construirRegresor("xgboost")
    with pytest.raises(ValueError):
        ef.construirRegresor(ef.B3, alpha=1)


def testSemillaEnArboles():
    assert ef.construirRegresor("rf").named_steps["modelo"].random_state == config.SEMILLA
    assert ef.construirRegresor("hgb").named_steps["modelo"].random_state == config.SEMILLA


def testColumnasFinales(datosCompletos):
    columnas = ef.columnasFinales(datosCompletos.X, ("precio", "desarrollador"),
                                  columnasExcluir=("precio_log",))
    assert columnas
    assert all(c.startswith(("precio_", "dev_")) for c in columnas)
    assert "precio_log" not in columnas
    assert not any(c.startswith("y_") for c in columnas)


def testColumnasFinalesVacias(datosCompletos):
    columnasPrecio = ef.columnasFinales(datosCompletos.X, ("precio",))
    with pytest.raises(ValueError):
        ef.columnasFinales(datosCompletos.X, ("precio",), columnasExcluir=columnasPrecio)


def testDividirFinal(datosCompletos):
    ajuste, prueba = ef.dividirFinal(datosCompletos)
    assert set(ajuste.conjunto) == {"train", "valid"}
    assert set(prueba.conjunto) == {"test"}
    assert len(ajuste.y) + len(prueba.y) == N_SINTETICOS


def testDividirFinalSinPrueba(monkeypatch):
    tabla, particion = tablaSintetica(n=N_SINTETICOS)
    monkeypatch.setattr(datos_modelo, "cargarTablaModelo", lambda: tabla.copy())
    monkeypatch.setattr(datos_modelo, "cargarParticion", lambda: particion.copy())
    datos = datos_modelo.prepararDatos()
    with pytest.raises(ValueError):
        ef.dividirFinal(datos)


# ---------------------------------------------------------------------------
# Predicción única en prueba
# ---------------------------------------------------------------------------

@pytest.fixture
def salidaPrueba(datosCompletos):
    return ef.prediccionesPrueba(
        datosCompletos,
        {"modelo": "hgb", "params": HGB_RAPIDO},
        ("precio", "ficha", "desarrollador"),
        {"modelo": "hgb", "params": HGB_RAPIDO, "umbral": 0.37},
    )


def testPrediccionesForma(datosCompletos, salidaPrueba):
    _, prueba = ef.dividirFinal(datosCompletos)
    n = len(prueba.y)
    assert set(salidaPrueba["regresion"]) == {ef.MODELO_FINAL, ef.B1, ef.B1_TRAIN_VALID, ef.B2, ef.B3}
    assert set(salidaPrueba["clasificacion"]) == {ef.CLASIFICADOR_FINAL, ef.PREVALENCIA,
                                                  ef.PREVALENCIA_COHORTE}
    for pred in list(salidaPrueba["regresion"].values()) + list(salidaPrueba["clasificacion"].values()):
        assert len(pred) == n
        assert np.isfinite(pred).all()


def testUmbralClasificadorFijo(salidaPrueba):
    """D-025: el umbral no se vuelve a elegir tras el reajuste."""

    assert salidaPrueba["umbrales"][ef.CLASIFICADOR_FINAL] == 0.37


def testBaselinesPrueba(datosCompletos, salidaPrueba):
    train = datosCompletos.subconjunto("train")
    reg = salidaPrueba["regresion"]
    assert np.allclose(reg[ef.B1], train.y.mean())
    assert np.allclose(reg[ef.B2], baselineCohortePrevia(datosCompletos, conjunto="test"))


def testReajusteConTrainYValidacion(datosCompletos, monkeypatch):
    """D-025: el modelo final y el clasificador se ajustan con train ∪ validación."""

    filasAjuste = {}

    class Espia:
        def __init__(self, nombre, base):
            self.nombre, self.base = nombre, base

        def fit(self, X, y):
            filasAjuste[self.nombre] = len(y)
            self.base.fit(X, y)
            self.classes_ = getattr(self.base, "classes_", None)
            return self

        def predict(self, X):
            return self.base.predict(X)

        def predict_proba(self, X):
            return self.base.predict_proba(X)

    original = ef.construirRegresor
    originalClasif = ef.construirClasificador
    monkeypatch.setattr(ef, "construirRegresor",
                        lambda n, **p: Espia("regresor", original(n, **p)))
    monkeypatch.setattr(ef, "construirClasificador",
                        lambda n, **p: Espia("clasificador", originalClasif(n, **p)))

    ef.prediccionesPrueba(datosCompletos, {"modelo": "hgb", "params": HGB_RAPIDO}, ("precio",),
                          {"modelo": "hgb", "params": HGB_RAPIDO, "umbral": 0.3})

    nAjuste = int(datosCompletos.conjunto.isin(["train", "valid"]).sum())
    assert filasAjuste == {"regresor": nAjuste, "clasificador": nAjuste}


def testPrediccionesReproducibles(datosCompletos):
    argumentos = ({"modelo": "hgb", "params": HGB_RAPIDO}, ("precio", "desarrollador"),
                  {"modelo": "hgb", "params": HGB_RAPIDO, "umbral": 0.3})
    a = ef.prediccionesPrueba(datosCompletos, *argumentos)
    b = ef.prediccionesPrueba(datosCompletos, *argumentos)
    assert np.array_equal(a["regresion"][ef.MODELO_FINAL], b["regresion"][ef.MODELO_FINAL])


# ---------------------------------------------------------------------------
# Métricas en prueba
# ---------------------------------------------------------------------------

def testTablasContrato(datosCompletos, salidaPrueba):
    _, prueba = ef.dividirFinal(datosCompletos)
    reg = ef.tablaRegresionPrueba(prueba.y, salidaPrueba["regresion"])
    cla = ef.tablaClasificacionPrueba(prueba.yBueno, salidaPrueba["clasificacion"],
                                      salidaPrueba["umbrales"])
    assert list(reg.columns) == ["modelo", "conjunto", "rmse", "mae", "sesgo"]
    assert list(cla.columns) == ["modelo", "conjunto", "auc", "precision", "recall",
                                 "umbral", "prevalencia"]
    assert reg["conjunto"].eq("test").all() and cla["conjunto"].eq("test").all()
    fila = cla.set_index("modelo").loc[ef.CLASIFICADOR_FINAL]
    assert fila["umbral"] == 0.37
    assert cla.set_index("modelo").loc[ef.PREVALENCIA, "auc"] == pytest.approx(0.5)


def testVerificarB1():
    tabla = pd.DataFrame([{"modelo": ef.B1, "conjunto": "test", "rmse": 0.1505,
                           "mae": 0.1, "sesgo": 0.0665}])
    esperado = {"rmse": 0.150, "sesgo": 0.067}
    assert ef.verificarB1(tabla, esperado, 0.002)["coincide"]
    assert not ef.verificarB1(tabla, esperado, 0.0001)["coincide"]


# ---------------------------------------------------------------------------
# Contraste de H0
# ---------------------------------------------------------------------------

def testGruposBootstrap():
    indice = pd.Index([10, 11, 12], name="app_id")
    grupos, tipo = ef.gruposBootstrap(indice)
    assert tipo == "juego" and grupos.nunique() == 3

    tabla = pd.Series({10: "a", 11: "a", 12: "b", 99: "c"})
    grupos, tipo = ef.gruposBootstrap(indice, tabla)
    assert tipo == "desarrollador" and list(grupos) == ["a", "a", "b"]

    with pytest.raises(ValueError):
        ef.gruposBootstrap(indice, pd.Series({10: "a"}))


def testContrasteSinDiferencia(constantes):
    rng = np.random.default_rng(config.SEMILLA)
    y = rng.uniform(0.5, 1, 300)
    pred = y + rng.normal(0, 0.1, 300)
    tabla = ef.contrasteH0(y, pred, pred, np.arange(300), nBootstrap=200)
    fila = tabla.set_index("metrica").loc["rmse"]
    assert fila["delta"] == 0 and fila["ic_inf"] <= 0 <= fila["ic_sup"]
    assert not fila["rechaza_h0"]


def testContrasteModeloMejor(constantes):
    rng = np.random.default_rng(config.SEMILLA)
    y = rng.uniform(0.5, 1, 300)
    modelo = y + rng.normal(0, 0.02, 300)
    referencia = np.full(300, y.mean())
    tabla = ef.contrasteH0(y, modelo, referencia, np.arange(300) % 40, nBootstrap=200)
    fila = tabla.set_index("metrica").loc["rmse"]
    assert fila["delta"] < 0 and fila["ic_sup"] < 0 and fila["rechaza_h0"]
    assert fila["n_grupos"] == 40
    assert fila["delta"] == pytest.approx(
        metricasRegresion(y, modelo)["rmse"] - metricasRegresion(y, referencia)["rmse"])


def testContrasteReproducibleYPorGrupo(constantes):
    rng = np.random.default_rng(config.SEMILLA)
    n = 400
    grupos = np.arange(n) % 20
    efectoGrupo = rng.normal(0, 0.1, 20)[grupos]   # errores correlacionados dentro del grupo
    y = rng.uniform(0.5, 1, n)
    modelo = y + efectoGrupo + rng.normal(0, 0.02, n)
    referencia = np.full(n, y.mean())
    a = ef.contrasteH0(y, modelo, referencia, grupos, nBootstrap=300)
    b = ef.contrasteH0(y, modelo, referencia, grupos, nBootstrap=300)
    porJuego = ef.contrasteH0(y, modelo, referencia, np.arange(n), nBootstrap=300)
    pd.testing.assert_frame_equal(a, b)
    # remuestrear por grupo refleja la dependencia: el error estándar es mayor
    assert a.loc[0, "ee"] > porJuego.loc[0, "ee"]


def testContrasteLongitudes(constantes):
    with pytest.raises(ValueError):
        ef.contrasteH0([0.5, 0.6], [0.5, 0.6], [0.5], [1, 2], nBootstrap=10)


def testContrasteUsaConfig(constantes):
    y = np.linspace(0.5, 1, 50)
    tabla = ef.contrasteH0(y, y, y + 0.01, np.arange(50))
    assert (tabla["n_bootstrap"] == config.N_BOOTSTRAP).all()


# ---------------------------------------------------------------------------
# Análisis de errores
# ---------------------------------------------------------------------------

def testEtiquetas():
    assert list(ef.etiquetaTrimestre(pd.to_datetime(["2023-08-03", "2024-12-31"]))) == [
        "2023T3", "2024T4"]
    precio = ef.etiquetaPrecio(pd.Series([0, 1, 5, np.nan]))
    assert list(precio) == ["0 gratis", "1 (0, 5]", "5 > 40", "sin dato"]
    assert sorted(precio[:3]) == list(precio[:3])
    assert list(ef.etiquetaHistorial(pd.Series([True, False]))) == ["sin historial", "con historial"]


def testErroresPorSubgrupo():
    y = np.array([0.5, 0.6, 0.7, 0.8, 0.9])
    pred = {"m": np.array([0.5, 0.5, 0.5, 0.5, 0.5])}
    etiquetas = ["a", "a", "b", "b", "b"]
    tabla = ef.erroresPorSubgrupo(y, pred, etiquetas, "prueba", minJuegos=3)
    assert tabla["n"].sum() == 5
    filaB = tabla.set_index("subgrupo").loc["b"]
    assert filaB["rmse"] == pytest.approx(metricasRegresion(y[2:], pred["m"][2:])["rmse"])
    assert bool(filaB["n_suficiente"]) and not bool(tabla.set_index("subgrupo").loc["a", "n_suficiente"])


def testErroresPorGeneroMinimo():
    X = pd.DataFrame({"gen_Action": [1] * 6 + [0] * 4, "gen_RPG": [1, 1] + [0] * 8})
    y = np.linspace(0.5, 0.9, 10)
    tabla = ef.erroresPorGenero(y, {"m": np.full(10, 0.7)}, X, minJuegos=5)
    assert set(tabla["subgrupo"]) == {"Action"}
    assert tabla["n"].iloc[0] == 6


def testCalibracion():
    rng = np.random.default_rng(config.SEMILLA)
    pred = rng.uniform(0.5, 1, 500)
    y = pred + rng.normal(0, 0.05, 500)
    tabla = ef.tablaCalibracion(y, pred, nBins=10)
    assert len(tabla) == 10 and tabla["n"].sum() == 500
    assert tabla["pred_media"].is_monotonic_increasing


# ---------------------------------------------------------------------------
# Script: la prueba no se abre si la lista falla; la corrida no se repite
# ---------------------------------------------------------------------------

def cargarScript():
    ruta = config.ROOT_DIR / "scripts" / "s2_07_evaluacion_final.py"
    spec = importlib.util.spec_from_file_location("s2_07_evaluacion_final", ruta)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


@pytest.fixture
def script(monkeypatch, tmp_path):
    modulo = cargarScript()
    monkeypatch.setattr(config, "REPORTS_DIR", tmp_path / "reports")
    monkeypatch.setattr(config, "ROOT_DIR", tmp_path)
    monkeypatch.setattr(config, "DATA_DIR", tmp_path / "data")
    return modulo


def hechosLimpios(script, tmp_path):
    return lambda: {
        "etiquetas": [ef.ETIQUETA_CANDIDATO], "candidatoEnHistoria": True, "estadoGit": "",
        "commit": "abc123",
        "existeMarca": (tmp_path / "reports" / "metrics" / script.NOMBRE_MARCA).exists(),
    }


def testEjecutarRequiereConfirmacion(script, monkeypatch):
    monkeypatch.setattr(script, "prepararDatos",
                        lambda **k: pytest.fail("No debe abrir la prueba"))
    assert script.main(["--ejecutar"]) == 1


def testListaFallidaNoAbrePrueba(script, monkeypatch, tmp_path):
    monkeypatch.setattr(script, "hechosRepositorio", hechosLimpios(script, tmp_path))
    monkeypatch.setattr(config, "PARAMS_CANDIDATO", {"modelo": None, "params": {}})
    monkeypatch.setattr(script, "prepararDatos",
                        lambda **k: pytest.fail("No debe abrir la prueba"))
    assert script.main(["--ejecutar", "--confirmo-una-sola-vez", "--bootstrap-por-juego"]) == 1
    assert not (tmp_path / "reports" / "metrics" / script.NOMBRE_MARCA).exists()


def testSinGruposFallaSinRespaldo(script, monkeypatch, tmp_path, constantes):
    monkeypatch.setattr(script, "hechosRepositorio", hechosLimpios(script, tmp_path))
    monkeypatch.setattr(config, "PARAMS_CANDIDATO", {"modelo": "hgb", "params": HGB_RAPIDO})
    monkeypatch.setattr(config, "PARAMS_CLASIFICADOR",
                        {"modelo": "hgb", "params": HGB_RAPIDO, "umbral": 0.3})
    monkeypatch.setattr(config, "GRUPOS_FINALES", ("precio", "desarrollador"))
    monkeypatch.setattr(script, "prepararDatos",
                        lambda **k: pytest.fail("No debe abrir la prueba"))
    assert script.main(["--ejecutar", "--confirmo-una-sola-vez"]) == 1


def testCorridaCompletaYNoSeRepite(script, monkeypatch, tmp_path, constantes, datosCompletos):
    monkeypatch.setattr(script, "hechosRepositorio", hechosLimpios(script, tmp_path))
    monkeypatch.setattr(config, "PARAMS_CANDIDATO", {"modelo": "hgb", "params": HGB_RAPIDO})
    monkeypatch.setattr(config, "PARAMS_CLASIFICADOR",
                        {"modelo": "hgb", "params": HGB_RAPIDO, "umbral": 0.3})
    monkeypatch.setattr(config, "GRUPOS_FINALES", ("precio", "ficha", "desarrollador"))
    monkeypatch.setattr(config, "N_BOOTSTRAP", 50)

    llamadas = []

    def prepararFalso(**kwargs):
        llamadas.append(kwargs)
        return datosCompletos

    monkeypatch.setattr(script, "prepararDatos", prepararFalso)

    assert script.main(["--ejecutar", "--confirmo-una-sola-vez", "--bootstrap-por-juego"]) == 0
    assert llamadas == [{"incluirPrueba": True}]

    metricas = tmp_path / "reports" / "metrics"
    marca = json.loads((metricas / script.NOMBRE_MARCA).read_text(encoding="utf-8"))
    assert marca["estado"] == "completada"
    assert marca["commit"] == "abc123" and marca["semilla"] == config.SEMILLA
    assert marca["remuestreo_bootstrap"] == "juego"
    for nombre in ("resultados_prueba", "contraste_h0", "errores_por_cohorte",
                   "errores_por_genero", "errores_por_precio", "errores_por_historial",
                   "calibracion", "predicciones_prueba"):
        assert (metricas / f"09_{nombre}.csv").exists()
    assert (tmp_path / "reports" / "figures" / "09_calibracion.png").exists()

    # segunda vez: la marca existe y la prueba no se vuelve a abrir
    assert script.main(["--ejecutar", "--confirmo-una-sola-vez", "--bootstrap-por-juego"]) == 1
    assert len(llamadas) == 1


def testCargarGruposFormatoPipeline(script, tmp_path):
    """Lee grupos_desarrollador.parquet tal como lo guarda el pipeline (S2-00, #81)."""

    from steam_exito.pipeline import gruposDesarrollador

    df = pd.DataFrame({"app_id": [1, 2, 3], "developers": ["['Valve']", "[' valve ']", "[]"]})
    ruta = tmp_path / "grupos.parquet"
    gruposDesarrollador(df, [1, 2, 3]).to_parquet(ruta)
    grupos = script.cargarGrupos(ruta)
    serie, tipo = ef.gruposBootstrap(pd.Index([3, 1, 2]), grupos)
    assert tipo == "desarrollador"
    assert list(serie) == ["sin_dev_3", "valve", "valve"]
