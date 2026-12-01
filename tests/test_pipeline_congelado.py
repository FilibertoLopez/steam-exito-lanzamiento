"""Integración con los datos congelados (S1-14): pipeline completo de punta a punta.

Corre ``correrPipeline()`` sin pasos pendientes sobre la versión congelada del 2026-11-24 y
fija las cifras de aceptación de S1-01 a S1-13: embudo de limpieza, columnas por bloque, nulos,
historial del desarrollador y del publisher, muestra de 28,708 juegos y partición temporal
(decisión 0003). Se omite si los datos no están en ``data/raw/``.
"""
import pandas as pd
import pytest

from steam_exito import config
from steam_exito.pipeline import correrPipeline

PASOS_ESPERADOS = [            # paso, filas antes, filas después
    ("tipos", 151_023, 151_023),
    ("fechas", 151_023, 150_941),
    ("precios", 150_941, 150_939),
    ("sin_dato", 150_939, 150_939),
    ("no_juegos", 150_939, 149_384),
    ("muestra", 149_384, 28_708),
]
COLUMNAS_POR_BLOQUE = {"precio_": 5, "fecha_": 5, "ficha_": 9, "gen_": 15, "cat_": 44, "idi_": 7,
                       "dev_": 4, "pub_": 6, "y_": 5}
PARTICION_ESPERADA = {"train": 20_098, "valid": 4_311, "test": 4_299}


def _hayDatos() -> bool:
    raw = config.DATA_DIR / "raw"
    return (raw / "steam_games_slim.parquet").exists() or any(raw.glob("steam_parte_*.parquet"))


pytestmark = pytest.mark.skipif(not _hayDatos(), reason="faltan los datos congelados en data/raw/")


@pytest.fixture(scope="module")
def resultado():
    return correrPipeline()


def test_sin_pasos_pendientes(resultado):
    assert resultado["omitidos"] == []


def test_embudo_de_limpieza(resultado):
    bitacora = resultado["bitacora"].set_index("paso")
    for paso, antes, despues in PASOS_ESPERADOS:
        assert (bitacora.loc[paso, "filas_antes"], bitacora.loc[paso, "filas_despues"]) == (antes, despues), paso


def test_tabla_ensamblada(resultado):
    tabla = resultado["tabla"]
    assert tabla.shape == (149_384, 103) and tabla["app_id"].is_unique
    for prefijo, n in COLUMNAS_POR_BLOQUE.items():
        assert len([c for c in tabla.columns if c.startswith(prefijo)]) == n, prefijo


def test_nulos_de_los_bloques(resultado):
    tabla = resultado["tabla"]
    for prefijo in ("fecha_", "ficha_", "gen_", "cat_"):
        assert int(tabla.filter(regex=f"^{prefijo}").isna().sum().sum()) == 0, prefijo
    sinPrecio = tabla["precio_sin_dato"]
    assert int(sinPrecio.sum()) == 1_291          # juegos retirados de la venta, tras quitar no-juegos
    for columna in ("precio_log", "precio_rango", "precio_pct_cohorte"):
        assert tabla[columna].isna().equals(sinPrecio), columna
    # idi_n_audio es la única columna de idiomas con nulos: doblaje desconocido (S1-06)
    idiomas = tabla.filter(regex="^idi_")
    assert idiomas.drop(columns="idi_n_audio").isna().sum().sum() == 0
    assert int(idiomas["idi_n_audio"].isna().sum()) == 31_707
    # En el historial, solo la proporción previa tiene nulos, y coinciden con *_sin_historial
    for prefijo in ("dev_", "pub_"):
        historial = tabla.filter(regex=f"^{prefijo}")
        assert historial.drop(columns=f"{prefijo}pct_pos_previo").isna().sum().sum() == 0, prefijo
        assert tabla[f"{prefijo}pct_pos_previo"].isna().equals(tabla[f"{prefijo}sin_historial"].astype(bool)), prefijo


def test_historial_en_la_muestra(resultado):
    """Cifras del EDA (docs/03 §6): cobertura y Spearman con y_pct_pos con la regla de 12 meses."""
    muestra = resultado["muestra"]
    for prefijo, cobertura, rho in (("dev_", 0.325, 0.474), ("pub_", 0.461, 0.450)):
        previo = muestra[f"{prefijo}pct_pos_previo"]
        assert previo.notna().mean() == pytest.approx(cobertura, abs=0.001), prefijo
        assert previo.corr(muestra["y_pct_pos"], method="spearman") == pytest.approx(rho, abs=0.001), prefijo


def test_muestra_y_particion(resultado):
    muestra, particion = resultado["muestra"], resultado["particion"]
    assert len(muestra) == 28_708 and muestra["y_n_resenas"].min() >= config.UMBRAL_RESENAS
    assert muestra["release_date"].dt.year.max() <= config.ANIO_MAX
    assert particion.value_counts().to_dict() == PARTICION_ESPERADA
    assert set(particion.index) == set(muestra["app_id"])
    fechas = muestra.set_index("app_id")["release_date"]
    hastaPorConjunto = fechas.groupby(particion).max()
    assert hastaPorConjunto["train"] == pd.Timestamp("2021-11-01")
    assert hastaPorConjunto["valid"] == pd.Timestamp("2023-08-02")
