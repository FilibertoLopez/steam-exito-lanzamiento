import numpy as np
import pandas as pd
import pytest

from steam_exito.limpieza_basica import convertirTipos, limpiarFechas, limpiarPrecios, marcarSinDato
from steam_exito.variables_ficha import variablesFicha
from tests.datos_mini import crearDfMini

COLUMNAS = {
    "ficha_mac", "ficha_linux", "ficha_n_plataformas", "ficha_logros_log", "ficha_tiene_logros",
    "ficha_tiene_sitio", "ficha_tiene_soporte_url", "ficha_tiene_correo_soporte", "ficha_aviso_adulto",
}


@pytest.fixture
def dfLimpio():
    return marcarSinDato(limpiarPrecios(limpiarFechas(convertirTipos(crearDfMini()))))


def test_variablesFicha_contrato(dfLimpio):
    salida = variablesFicha(dfLimpio)
    assert salida.index.name == "app_id"
    assert list(salida.index) == list(dfLimpio["app_id"])
    assert set(salida.columns) == COLUMNAS


def test_variablesFicha_no_modifica_entrada(dfLimpio):
    copia = dfLimpio.copy()
    variablesFicha(dfLimpio)
    pd.testing.assert_frame_equal(dfLimpio, copia)


def test_plataformas(dfLimpio):
    salida = variablesFicha(dfLimpio)
    assert not salida.loc[1, "ficha_mac"] and not salida.loc[1, "ficha_linux"]
    assert salida.loc[1, "ficha_n_plataformas"] == 1                 # solo Windows
    assert salida.loc[11, "ficha_linux"] and salida.loc[11, "ficha_n_plataformas"] == 2


def test_n_plataformas_extremos(dfLimpio):
    df = dfLimpio.copy()
    for col in ("windows", "mac", "linux"):
        df[col] = df[col].astype("boolean")
        df.loc[df.app_id == 2, col] = False                            # ninguna plataforma
        df.loc[df.app_id == 3, col] = True                             # las tres
    salida = variablesFicha(df)
    assert salida.loc[2, "ficha_n_plataformas"] == 0
    assert salida.loc[3, "ficha_n_plataformas"] == 3


def test_mac_nulo_es_false(dfLimpio):
    df = dfLimpio.copy()
    df["mac"] = df["mac"].astype("boolean")
    df.loc[df.app_id == 2, "mac"] = pd.NA
    salida = variablesFicha(df)
    assert salida.loc[2, "ficha_mac"] == False                       # noqa: E712
    assert salida["ficha_mac"].dtype == bool


def test_logros(dfLimpio):
    df = dfLimpio.copy()
    df.loc[df.app_id == 2, "achievements"] = 0
    df.loc[df.app_id == 3, "achievements"] = pd.NA
    salida = variablesFicha(df)
    assert salida.loc[1, "ficha_tiene_logros"] and salida.loc[1, "ficha_logros_log"] == pytest.approx(np.log1p(10))
    for appId in (2, 3):                                               # 0 y nulo = sin logros
        assert not salida.loc[appId, "ficha_tiene_logros"] and salida.loc[appId, "ficha_logros_log"] == 0


def test_indicadores_has(dfLimpio):
    salida = variablesFicha(dfLimpio)
    assert salida.loc[1, "ficha_tiene_sitio"] and salida.loc[1, "ficha_tiene_correo_soporte"]
    assert not salida.loc[1, "ficha_tiene_soporte_url"] and not salida.loc[1, "ficha_aviso_adulto"]


def test_sin_dlc_ni_metacritic(dfLimpio):
    columnas = variablesFicha(dfLimpio).columns
    assert not [c for c in columnas if "dlc" in c or "metacritic" in c]
