"""Pruebas de S1-07: historial del desarrollador, sin información futura."""
import numpy as np
import pandas as pd
import pytest
from tests.datos_mini import crearDfMini

from steam_exito.variables_desarrollador import variablesDesarrollador


def _base():
    return pd.DataFrame([
        (1, "2019-01-01", '["A"]', 80, 20),
        (2, "2020-01-01", '["A"]', 90, 10),
        (3, "2020-01-01", '["A"]', 50, 50),  # misma fecha
        (4, "2020-06-01", '["B"]', 95, 5),
        (5, "2021-02-01", '["A", "B"]', 30, 70),
        (6, "2023-06-01", '["A"]', 1, 99),   # futuro
        (7, "2021-02-01", '[]', 80, 20),
        (8, "2020-07-01", '["B"]', 1, 0),  # insuficientes reseñas
    ], columns=["app_id", "release_date", "developers", "positive", "negative"])


def test_contrato_y_resultados():
    df = _base()
    out = variablesDesarrollador(df, mesesMinimos=12, umbralResenas=50)
    assert out.index.name == "app_id"
    assert list(out.index) == list(df.app_id)
    assert set(out.columns) == {"dev_n_previos", "dev_n_previos_maduros", "dev_pct_pos_previo", "dev_sin_historial"}
    assert out.loc[5, "dev_n_previos"] == 3  # máximo de A (3) y B (2)
    assert out.loc[5, "dev_n_previos_maduros"] == 3  # A: 2019 + dos de 2020, B no maduro
    assert out.loc[5, "dev_pct_pos_previo"] == pytest.approx((.8+.9+.5)/3)
    assert bool(out.loc[7, "dev_sin_historial"])
    assert np.isnan(out.loc[7, "dev_pct_pos_previo"])


def test_cambio_en_juego_futuro_no_afecta_el_pasado():
    df = _base()
    antes = variablesDesarrollador(df)
    df.loc[df.app_id == 6, ["positive", "negative"]] = [99, 1]
    despues = variablesDesarrollador(df)
    pd.testing.assert_frame_equal(antes.loc[[1,2,3,4,5,7,8]], despues.loc[[1,2,3,4,5,7,8]])


def test_mismo_dia_no_cuenta_como_previo():
    out = variablesDesarrollador(_base(), mesesMinimos=0)
    assert out.loc[2, "dev_n_previos"] == 1
    assert out.loc[3, "dev_n_previos"] == 1
    assert out.loc[2, "dev_n_previos_maduros"] == 1
    assert out.loc[3, "dev_n_previos_maduros"] == 1


def test_menos_de_doce_meses_no_es_maduro():
    out = variablesDesarrollador(_base(), mesesMinimos=12)
    assert out.loc[2, "dev_n_previos"] == 1
    assert out.loc[2, "dev_n_previos_maduros"] == 1
    # Al 2020-07, B de 2020-06 cuenta como previo pero no como maduro
    assert out.loc[8, "dev_n_previos"] == 1
    assert out.loc[8, "dev_n_previos_maduros"] == 0


def test_no_modifica_entrada_y_respeta_faltantes():
    df = _base()
    original = df.copy(deep=True)
    salida = variablesDesarrollador(df)
    pd.testing.assert_frame_equal(df, original)
    assert bool(salida.loc[1, "dev_sin_historial"])


def test_colaboraciones_no_duplican_antecedentes():
    """Un juego de A y B aparece una sola vez en el historial del siguiente."""
    datos = pd.DataFrame([
        (10, "2019-01-01", '["A"]', 80, 20),
        (11, "2019-03-01", '["A", "B"]', 90, 10),
        (12, "2019-05-01", '["B"]', 70, 30),
        (13, "2021-01-01", '["A", "B"]', 50, 50),
    ], columns=["app_id", "release_date", "developers", "positive", "negative"])
    resultado = variablesDesarrollador(datos, mesesMinimos=12, umbralResenas=50)
    # A tiene dos antecedentes y B tiene dos: el máximo individual es 2.
    assert resultado.loc[13, "dev_n_previos"] == 2
    # Los tres juegos anteriores son distintos: el 11 no debe contarse dos veces.
    assert resultado.loc[13, "dev_n_previos_maduros"] == 3
    assert resultado.loc[13, "dev_pct_pos_previo"] == pytest.approx(.8)
    assert not bool(resultado.loc[13, "dev_sin_historial"])


def test_deduplicacion_despues_de_los_filtros():
    """Los antecedentes compartidos inmaduros o sin reseñas no aportan."""
    datos = pd.DataFrame([
        (20, "2018-01-01", '["A", "B"]', 60, 40),
        (21, "2019-06-01", '["A", "B"]', 90, 10),  # 6 meses, inmaduro
        (22, "2018-03-01", '["B"]', 1, 0),         # solo una reseña
        (23, "2020-01-01", '["A", "B"]', 50, 50),
    ], columns=["app_id", "release_date", "developers", "positive", "negative"])
    resultado = variablesDesarrollador(datos, mesesMinimos=12, umbralResenas=50)
    assert resultado.loc[23, "dev_n_previos_maduros"] == 1
    assert resultado.loc[23, "dev_pct_pos_previo"] == pytest.approx(.6)

def test_historial_con_datos_mini():
    """Valida el historial con los datos comunes del equipo."""
    df = crearDfMini()

    resultado = variablesDesarrollador(
        df,
        mesesMinimos=12,
        umbralResenas=50
    )

    # El juego 3 tiene dos antecedentes maduros del Estudio A.
    assert resultado.loc[3, "dev_n_previos"] == 2
    assert resultado.loc[3, "dev_n_previos_maduros"] == 2
    assert resultado.loc[3, "dev_pct_pos_previo"] == pytest.approx(0.85)
    assert not bool(resultado.loc[3, "dev_sin_historial"])

    # El juego 6 pertenece al Estudio C y no tiene antecedentes.
    assert resultado.loc[6, "dev_n_previos"] == 0
    assert resultado.loc[6, "dev_n_previos_maduros"] == 0
    assert np.isnan(resultado.loc[6, "dev_pct_pos_previo"])
    assert bool(resultado.loc[6, "dev_sin_historial"])