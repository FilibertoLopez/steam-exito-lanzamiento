"""Integración con los datos congelados (S1-14): limpieza y bloques que ya están en ``main``.

Corre el pipeline completo con ``permitirPendientes=True`` sobre la versión congelada del
2026-11-24 y fija las cifras de aceptación de lo que ya está integrado (S1-01 a S1-06). Las
funciones pendientes se omiten; cuando entren, esta prueba sigue siendo válida porque solo
revisa los pasos y bloques ya implementados. Se omite si los datos no están en ``data/raw/``.
"""
import pytest

from steam_exito import config
from steam_exito.pipeline import correrPipeline

PASOS_ESPERADOS = [            # paso, filas antes, filas después
    ("tipos", 151_023, 151_023),
    ("fechas", 151_023, 150_941),
    ("precios", 150_941, 150_939),
    ("sin_dato", 150_939, 150_939),
    ("no_juegos", 150_939, 149_384),
]
COLUMNAS_POR_BLOQUE = {"precio_": 5, "fecha_": 5, "ficha_": 9, "gen_": 15, "cat_": 44, "idi_": 7}
IMPLEMENTADOS = ["tipos", "fechas", "precios", "sin_dato", "no_juegos",
                 "precio", "fecha", "ficha", "generos", "categorias", "idiomas"]


def _hayDatos() -> bool:
    raw = config.DATA_DIR / "raw"
    return (raw / "steam_games_slim.parquet").exists() or any(raw.glob("steam_parte_*.parquet"))


pytestmark = pytest.mark.skipif(not _hayDatos(), reason="faltan los datos congelados en data/raw/")


@pytest.fixture(scope="module")
def resultado():
    return correrPipeline(permitirPendientes=True)


def test_implementados_no_se_omiten(resultado):
    omitidos = {o.split(" ")[0] for o in resultado["omitidos"]}
    assert not omitidos & set(IMPLEMENTADOS)


def test_embudo_de_limpieza(resultado):
    bitacora = resultado["bitacora"].set_index("paso")
    for paso, antes, despues in PASOS_ESPERADOS:
        assert (bitacora.loc[paso, "filas_antes"], bitacora.loc[paso, "filas_despues"]) == (antes, despues), paso


def test_tabla_ensamblada(resultado):
    tabla = resultado["tabla"]
    assert len(tabla) == 149_384 and tabla["app_id"].is_unique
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
