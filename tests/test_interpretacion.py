"""Pruebas sintéticas de la interpretación del modelo (S2-08, #54)."""

import numpy as np
import pandas as pd
import pytest
from sklearn.linear_model import LinearRegression

from steam_exito.interpretacion import dependenciaParcial, importanciaPermutacion
from tests.datos_sinteticos import tablaSintetica


def test_importancia_recupera_variable_relevante():
    tabla, particion = tablaSintetica()
    X = tabla.set_index("app_id")[["precio_log", "idi_n_idiomas"]].copy()
    y = 0.2 + 0.1 * X["precio_log"]
    train = particion.reindex(X.index).eq("train")
    valid = particion.reindex(X.index).eq("valid")
    modelo = LinearRegression().fit(X.loc[train], y.loc[train])
    Xvalid, yvalid = X.loc[valid], y.loc[valid]
    original = Xvalid.copy()

    resultado = importanciaPermutacion(modelo, Xvalid, yvalid)

    assert resultado.iloc[0]["variable"] == "precio_log"
    assert resultado.iloc[0]["ic_inf"] > 0
    assert resultado.iloc[1]["delta_rmse"] == pytest.approx(0, abs=1e-12)
    pd.testing.assert_frame_equal(Xvalid, original)
    pd.testing.assert_frame_equal(
        resultado, importanciaPermutacion(modelo, Xvalid, yvalid)
    )


def test_permutacion_conjunta_preserva_relaciones():
    tabla, _ = tablaSintetica()
    X = tabla.set_index("app_id")[["precio_log", "idi_n_idiomas"]].copy()
    X["copia_precio"] = X["precio_log"]
    y = X["precio_log"].copy()

    class ModeloSintetico:
        def predict(self, datos):
            # si las columnas se permutan juntas conservan su igualdad
            np.testing.assert_array_equal(datos["precio_log"], datos["copia_precio"])
            return datos["precio_log"].to_numpy()

    resultado = importanciaPermutacion(
        ModeloSintetico(), X, y,
        grupos={"precio": ("precio_log", "copia_precio")},
    )
    assert resultado.iloc[0]["n_columnas"] == 2
    assert resultado.iloc[0]["delta_rmse"] > 0


def test_dependencia_parcial_lineal():
    tabla, _ = tablaSintetica()
    X = tabla.set_index("app_id")[["precio_log", "idi_n_idiomas"]].copy()
    y = 0.2 + 0.1 * X["precio_log"] + 0.01 * X["idi_n_idiomas"]
    modelo = LinearRegression().fit(X, y)
    original = X.copy()
    rejilla = [0, 1, 2]

    resultado = dependenciaParcial(modelo, X, "precio_log", rejilla)
    esperado = 0.2 + 0.1 * np.array(rejilla) + 0.01 * X["idi_n_idiomas"].mean()

    np.testing.assert_allclose(resultado["pred_media"], esperado)
    assert resultado["n"].eq(len(X)).all()
    pd.testing.assert_frame_equal(X, original)


def test_entradas_invalidas():
    tabla, _ = tablaSintetica()
    X = tabla.set_index("app_id")[["precio_log"]].copy()
    y = X["precio_log"].copy()
    modelo = LinearRegression().fit(X, y)

    with pytest.raises(ValueError, match="mismo índice"):
        importanciaPermutacion(modelo, X, y.iloc[::-1])
    with pytest.raises(ValueError, match="al menos dos"):
        importanciaPermutacion(modelo, X, y, nRepeticiones=1)
    with pytest.raises(ValueError, match="no disponibles"):
        importanciaPermutacion(modelo, X, y, grupos={"otro": ("no_existe",)})
    with pytest.raises(ValueError, match="rejilla"):
        dependenciaParcial(modelo, X, "precio_log", [np.nan])


@pytest.fixture
def evidenciaSintetica():
    """Tablas pequeñas con estados de contraste conocidos, sin datos reales."""
    from steam_exito import config

    grupos = pd.DataFrame([
        {"variable": nombre, "delta_rmse": 0.04 if nombre == "desarrollador" else 0.01,
         "ic_inf": 0.035 if nombre == "desarrollador" else 0.005,
         "ic_sup": 0.045 if nombre == "desarrollador" else 0.015}
        for nombre in config.GRUPOS_FINALES
    ])
    subgrupos = pd.DataFrame([
        {"variable": nombre, "delta_rmse": 0.01, "ic_inf": 0.005, "ic_sup": 0.015}
        for nombre in ("generos_juego", "marketing")
    ])
    anclas = {
        "historial_q25": 0.70, "historial_q75": 0.85,
        "casual": 0.03, "mmo": -0.04, "early_access": -0.01,
        "precio_gratis": 0.70, "precio_bajo": 0.72,
        "precio_medio_1": 0.80, "precio_medio_2": 0.79, "precio_alto": 0.71,
        "idiomas_bajo": 0.70, "idiomas_medio": 0.76, "idiomas_alto": 0.78,
        "logros": 0.02, "cloud": 0.03, "control": -0.01,
    }
    return grupos, subgrupos, anclas


def test_contraste_hipotesis_respaldadas(evidenciaSintetica):
    import json
    from steam_exito.interpretacion import contrasteHipotesis

    grupos, subgrupos, anclas = evidenciaSintetica
    resultado = contrasteHipotesis(grupos, subgrupos, anclas, {"H6": "ablación sintética"})
    assert resultado["id"].tolist() == [f"H{i}" for i in range(1, 7)]
    assert resultado["estado"].tolist() == ["respaldada"] * 5 + ["no concluyente"]
    assert resultado["evidencia_eda"].str.len().gt(0).all()
    assert resultado["regla"].str.len().gt(0).all()
    h6 = resultado.iloc[-1]
    assert json.loads(h6["resultado"])["delta_rmse_plataformas"] is None
    assert h6["evidencia_complementaria"] == "ablación sintética"


def test_contraste_hipotesis_no_respaldadas(evidenciaSintetica):
    from steam_exito.interpretacion import contrasteHipotesis

    grupos, subgrupos, anclas = evidenciaSintetica
    grupos.loc[grupos["variable"].eq("desarrollador"), ["delta_rmse", "ic_inf", "ic_sup"]] = [0.001, 0, 0.002]
    grupos.loc[grupos["variable"].eq("generos"), ["delta_rmse", "ic_inf", "ic_sup"]] = [-0.01, -0.015, -0.005]
    anclas.update(precio_medio_1=0.60, precio_medio_2=0.61,
                  idiomas_medio=0.71, idiomas_alto=0.80,
                  logros=-0.02, cloud=0, control=-0.01)
    resultado = contrasteHipotesis(grupos, subgrupos, anclas)
    assert resultado["estado"].tolist() == ["no respaldada"] * 5 + ["no concluyente"]


def test_contraste_hipotesis_inciertas(evidenciaSintetica):
    from steam_exito.interpretacion import contrasteHipotesis

    grupos, subgrupos, anclas = evidenciaSintetica
    grupos.loc[grupos["variable"].eq("precio"), ["delta_rmse", "ic_inf", "ic_sup"]] = [0.04, 0.035, 0.045]
    subgrupos.loc[subgrupos["variable"].eq("marketing"), "ic_inf"] = -0.005
    anclas.update(precio_medio_2=np.nan, idiomas_medio=0.70, cloud=-0.01)
    resultado = contrasteHipotesis(grupos, subgrupos, anclas)
    assert resultado["estado"].eq("no concluyente").all()


def test_contraste_hipotesis_rechaza_esquema_invalido(evidenciaSintetica):
    from steam_exito.interpretacion import contrasteHipotesis

    grupos, subgrupos, anclas = evidenciaSintetica
    with pytest.raises(ValueError, match="duplicados"):
        contrasteHipotesis(pd.concat([grupos, grupos]), subgrupos, anclas)
    with pytest.raises(ValueError, match="sin ficha"):
        contrasteHipotesis(pd.concat([grupos, grupos.iloc[[0]].assign(variable="ficha")]), subgrupos, anclas)
    grupos.loc[0, "ic_sup"] = -1
    with pytest.raises(ValueError, match="intervalo inválido"):
        contrasteHipotesis(grupos, subgrupos, anclas)
