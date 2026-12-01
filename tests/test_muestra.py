"""Pruebas de construirObjetivo (S1-10) y filtrarMuestra (S1-11).

Los valores esperados se calcularon a mano sobre tests/datos_mini.py; la tabla de referencia está
en el docstring de cada prueba.
"""
import numpy as np
import pandas as pd
import pytest

from steam_exito import config
from steam_exito import contrato
from steam_exito.muestra import construirObjetivo, filtrarMuestra, sensibilidadMuestra
from tests.datos_mini import crearDfMini


@pytest.fixture(autouse=True)
def sin_agrupar(monkeypatch):
    """Los datos mini tienen 1 a 3 juegos por año: sin esto todos caerían en una sola cohorte.
    Se desactiva el agrupamiento (mínimo = 1) salvo en la prueba que lo ejercita."""
    monkeypatch.setattr(config, "COHORTE_MIN_JUEGOS", 1)


def _objetivo(umbral=50):
    return construirObjetivo(crearDfMini(), umbral=umbral)


def test_forma_y_prefijo():
    y = _objetivo()
    assert y.index.name == "app_id" and len(y) == 12
    assert list(y.columns) == ["y_n_resenas", "y_pct_pos", "y_wilson_inf", "y_pct_cohorte", "y_bueno"]


def test_proporcion_positiva():
    y = _objetivo()
    assert y.loc[2, "y_n_resenas"] == 100                       # 90 + 10
    assert y.loc[2, "y_pct_pos"] == pytest.approx(0.90)         # 90 / 100
    assert y.loc[5, "y_pct_pos"] == pytest.approx(500 / 600)


def test_sin_resenas_es_nan_no_cero():
    y = _objetivo()
    assert y.loc[6, "y_n_resenas"] == 0
    assert np.isnan(y.loc[6, "y_pct_pos"]) and np.isnan(y.loc[6, "y_wilson_inf"])
    assert np.isnan(y.loc[6, "y_pct_cohorte"]) and np.isnan(y.loc[6, "y_bueno"])


def test_wilson_penaliza_pocas_resenas():
    df = crearDfMini().iloc[:2].copy()
    df["positive"] = [3, 300]
    df["negative"] = [0, 0]
    y = construirObjetivo(df)
    assert y["y_pct_pos"].eq(1.0).all()
    assert y.iloc[0]["y_wilson_inf"] < y.iloc[1]["y_wilson_inf"] < 1.0
    assert y.iloc[0]["y_wilson_inf"] == pytest.approx(0.4385, abs=1e-3)   # 3 de 3, z = 1.96


def test_wilson_nunca_supera_la_proporcion():
    y = _objetivo().dropna(subset=["y_pct_pos"])
    assert (y["y_wilson_inf"] <= y["y_pct_pos"] + 1e-12).all()


def test_percentil_dentro_del_anio_solo_entre_elegibles():
    y = _objetivo(umbral=50)
    # 2024: juegos 9 (0.60), 8 (0.80) y 12 (0.90, exactamente 50 reseñas)
    assert y.loc[9, "y_pct_cohorte"] == pytest.approx(1 / 3)
    assert y.loc[8, "y_pct_cohorte"] == pytest.approx(2 / 3)
    assert y.loc[12, "y_pct_cohorte"] == pytest.approx(1.0)
    assert y.loc[12, "y_bueno"] == 1 and y.loc[8, "y_bueno"] == 0 and y.loc[9, "y_bueno"] == 0


def test_bajo_el_umbral_no_es_elegible():
    y = _objetivo(umbral=50)
    assert y.loc[11, "y_n_resenas"] == 6
    assert np.isnan(y.loc[11, "y_pct_cohorte"]) and np.isnan(y.loc[11, "y_bueno"])
    assert not np.isnan(y.loc[11, "y_pct_pos"])      # el objetivo en sí sí existe


def test_cambiar_el_umbral_cambia_los_elegibles():
    y = _objetivo(umbral=100)
    assert np.isnan(y.loc[12, "y_pct_cohorte"])      # 50 reseñas ya no alcanza
    assert y.loc[8, "y_pct_cohorte"] == pytest.approx(1.0)   # 2024 solo con 8 (0.80) y 9 (0.60)


def test_fecha_invalida_no_tiene_cohorte():
    y = _objetivo()
    assert np.isnan(y.loc[7, "y_pct_cohorte"]) and not np.isnan(y.loc[7, "y_pct_pos"])


def test_sin_fuga_entre_anios():
    """Cambiar un juego de otro año no altera el percentil de una cohorte (regla anti-fuga 5)."""
    base = _objetivo()
    df = crearDfMini()
    df.loc[df["app_id"] == 11, ["positive", "negative"]] = [5000, 5]     # juego de 2025
    cambiado = construirObjetivo(df)
    assert cambiado.loc[[8, 9, 12], "y_pct_cohorte"].equals(base.loc[[8, 9, 12], "y_pct_cohorte"])


def test_no_modifica_la_entrada():
    df = crearDfMini()
    copia = df.copy()
    construirObjetivo(df)
    pd.testing.assert_frame_equal(df, copia)


def test_acepta_fechas_ya_convertidas():
    df = crearDfMini()
    df["release_date"] = pd.to_datetime(df["release_date"], errors="coerce")
    pd.testing.assert_frame_equal(construirObjetivo(df), _objetivo())


def test_cohortes_pequenas_se_agrupan(monkeypatch):
    """Con mínimo = 3, solo 2024 (3 juegos) es cohorte propia; 2018-2023 forman una sola.
    Elegibles de esa cohorte: 1 (0.80), 2 (0.90), 3 (0.30), 4 (0.80), 5 (0.833), 10 (0.80)."""
    monkeypatch.setattr(config, "COHORTE_MIN_JUEGOS", 3)
    y = _objetivo(umbral=50)
    assert y.loc[3, "y_pct_cohorte"] == pytest.approx(1 / 6)                    # el peor
    assert y.loc[[1, 4, 10], "y_pct_cohorte"].eq(0.5).all()                     # empate: rango medio
    assert y.loc[5, "y_pct_cohorte"] == pytest.approx(5 / 6)
    assert y.loc[2, "y_pct_cohorte"] == pytest.approx(1.0)                      # el mejor
    assert y.loc[[2, 5], "y_bueno"].eq(1).all() and y.loc[[1, 3, 4, 10], "y_bueno"].eq(0).all()
    assert y.loc[8, "y_pct_cohorte"] == pytest.approx(2 / 3)                    # 2024 no cambia


def _dfMuestra():
    return pd.DataFrame({
        "app_id": [1, 2, 3, 4, 5, 6, 7, 8, 9],
        "release_date": pd.to_datetime([
            "2018-01-01",
            "2019-01-01",
            "2024-12-31",
            "2025-01-01",
            "2024-06-01",
            None,
            "2024-06-01",
            "2024-06-01",
            "2020-06-01",
        ]),
        "y_n_resenas": [50, 50, 100, 100, np.nan, 100, 30, 101, 49],
        "otro": list("abcdefghi"),
    })


def test_filtrar_umbral_exacto_limites_anio_y_fecha_nula():
    df = _dfMuestra()
    salida = filtrarMuestra(df, umbral=50, anioMax=2024, anioMin=2019)
    assert salida["app_id"].tolist() == [2, 3, 8]


def test_filtrar_anio_minimo_none_sin_limite_inferior():
    df = _dfMuestra()
    salida = filtrarMuestra(df, umbral=50, anioMax=2024, anioMin=None)
    assert 1 in salida["app_id"].values


def test_filtrar_valores_por_defecto():
    df = _dfMuestra()
    salidaPorDefecto = filtrarMuestra(df)
    salidaExplicita = filtrarMuestra(
        df,
        umbral=config.UMBRAL_RESENAS,
        anioMax=config.ANIO_MAX,
        anioMin=config.ANIO_MIN,
    )
    pd.testing.assert_frame_equal(salidaPorDefecto, salidaExplicita)


def test_filtrar_resenas_exactas_y_umbral_personalizado():
    df = _dfMuestra()

    salida50 = filtrarMuestra(df, umbral=50, anioMax=2024, anioMin=None)
    salida30 = filtrarMuestra(df, umbral=30, anioMax=2024, anioMin=None)

    assert 2 in salida50["app_id"].values
    assert 1 in salida50["app_id"].values
    assert 9 not in salida50["app_id"].values
    assert 7 in salida30["app_id"].values
    assert len(salida30) > len(salida50)


def test_filtrar_anio_maximo_incluido_y_superior_excluido():
    df = pd.DataFrame({
        "app_id": [1, 2],
        "release_date": pd.to_datetime(["2024-12-31", "2025-01-01"]),
        "y_n_resenas": [50, 50],
    })
    salida = filtrarMuestra(df, umbral=50, anioMax=2024, anioMin=None)
    assert salida["app_id"].tolist() == [1]


def test_filtrar_excluye_fecha_y_resenas_nulas():
    df = _dfMuestra()
    salida = filtrarMuestra(df, umbral=1, anioMax=2024, anioMin=None)
    assert 5 not in salida["app_id"].values
    assert 6 not in salida["app_id"].values


def test_filtrar_no_modifica_y_conserva_columnas_y_orden():
    df = _dfMuestra()
    copia = df.copy()

    salida = filtrarMuestra(df, umbral=100, anioMax=2024, anioMin=None)

    pd.testing.assert_frame_equal(df, copia)
    assert salida is not df
    assert list(salida.columns) == list(df.columns)
    assert salida["app_id"].tolist() == [3, 8]


def test_filtrar_sin_resultados_devuelve_vacio_con_mismas_columnas():
    df = _dfMuestra()
    salida = filtrarMuestra(df, umbral=1000, anioMax=2024, anioMin=None)
    assert salida.empty
    assert list(salida.columns) == list(df.columns)
    pd.testing.assert_frame_equal(
        salida.dtypes.to_frame().T,
        df.iloc[:0].dtypes.to_frame().T,
    )


def test_bajar_umbral_nunca_reduce_filas():
    df = _dfMuestra()
    conteoMayor = len(filtrarMuestra(df, umbral=30, anioMax=2024, anioMin=None))
    conteoMenor = len(filtrarMuestra(df, umbral=10, anioMax=2024, anioMin=None))
    assert conteoMenor >= conteoMayor


def test_filtrar_registra_bitacora():
    contrato.BITACORA.clear()
    df = _dfMuestra()
    filtrarMuestra(df)
    bitacora = contrato.resumenBitacora()
    assert list(bitacora["paso"]) == ["muestra"]
    assert bitacora.loc[0, "funcion"] == "filtrarMuestra"
    assert bitacora.loc[0, "filas_antes"] == len(df)


def _dfSensibilidad():
    return pd.DataFrame({
        "app_id": [1, 2, 3, 4, 5, 6, 7],
        "release_date": pd.to_datetime([
            "2018-01-01",
            "2019-01-01",
            "2020-01-01",
            "2021-01-01",
            "2024-12-31",
            "2025-01-01",
            None,
        ]),
        "y_n_resenas": [30, 50, 100, 100, 10, 200, 40],
        "y_pct_pos": [0.6, 0.8, 0.9, 0.7, 0.4, 0.99, 0.2],
    })


def test_sensibilidad_forma_columnas_y_orden_por_defecto():
    resultado = sensibilidadMuestra(_dfSensibilidad())

    assert resultado.shape == (6, 6)
    assert resultado.columns.tolist() == [
        "umbral",
        "anio_min",
        "n_juegos",
        "pct_pos_media",
        "pct_pos_desv",
        "pct_universo",
    ]
    assert list(zip(resultado["umbral"], resultado["anio_min"])) == [
        (30, "todo"),
        (30, 2019),
        (50, "todo"),
        (50, 2019),
        (100, "todo"),
        (100, 2019),
    ]


def test_sensibilidad_calcula_metricas_y_porcentaje_del_universo():
    resultado = sensibilidadMuestra(_dfSensibilidad())
    fila = resultado.iloc[0]

    assert fila["n_juegos"] == 4
    assert fila["pct_pos_media"] == pytest.approx(0.75)
    assert fila["pct_pos_desv"] == pytest.approx(np.sqrt(1 / 60))
    assert fila["pct_universo"] == pytest.approx(80.0)


def test_sensibilidad_etiqueta_anio_minimo_none_como_todo():
    resultado = sensibilidadMuestra(_dfSensibilidad())
    assert resultado["anio_min"].tolist()[::2] == ["todo", "todo", "todo"]


def test_sensibilidad_grupo_vacio_devuelve_cero_y_metricas_nulas():
    resultado = sensibilidadMuestra(
        _dfSensibilidad(),
        umbrales=(1000,),
        aniosMin=(2019,),
    )
    fila = resultado.iloc[0]

    assert fila["n_juegos"] == 0
    assert np.isnan(fila["pct_pos_media"])
    assert np.isnan(fila["pct_pos_desv"])
    assert fila["pct_universo"] == 0


def test_sensibilidad_mayor_umbral_y_anio_minimo_no_aumentan_muestra():
    resultado = sensibilidadMuestra(
        _dfSensibilidad(),
        umbrales=(30, 50, 100),
        aniosMin=(None, 2019, 2020),
    )
    total = resultado[resultado["anio_min"] == "todo"].set_index("umbral")["n_juegos"]
    desde2019 = resultado[resultado["anio_min"] == 2019].set_index("umbral")["n_juegos"]
    desde2020 = resultado[resultado["anio_min"] == 2020].set_index("umbral")["n_juegos"]

    assert total.loc[30] >= total.loc[50] >= total.loc[100]
    assert desde2019.loc[30] >= desde2019.loc[50] >= desde2019.loc[100]
    assert desde2019.loc[30] >= desde2020.loc[30]


def test_sensibilidad_acepta_parametros_personalizados_y_ordena_combinaciones():
    resultado = sensibilidadMuestra(
        _dfSensibilidad(),
        umbrales=(50, 30),
        aniosMin=(2020, None),
    )

    assert list(zip(resultado["umbral"], resultado["anio_min"])) == [
        (30, "todo"),
        (30, 2020),
        (50, "todo"),
        (50, 2020),
    ]


def test_sensibilidad_no_modifica_entrada_ni_registra_bitacora():
    df = _dfSensibilidad()
    copia = df.copy()
    contrato.BITACORA.clear()

    sensibilidadMuestra(df)

    pd.testing.assert_frame_equal(df, copia)
    assert contrato.BITACORA == []
