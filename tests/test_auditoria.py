"""Pruebas S1-09: auditoría anual de variables Pre*."""
import numpy as np
import pandas as pd
import pytest
from steam_exito import config
from steam_exito.auditoria import auditarPreEstrella
from tests.datos_mini import crearDfMini


def test_tabla_columnas_ordenadas_y_sin_mutar_entrada():
    entrada = crearDfMini()
    copia = entrada.copy(deep=True)
    salida = auditarPreEstrella(entrada)
    assert salida.index.name == "anio"
    assert list(salida.columns) == ["precio_mediano", "pct_gratis", "n_idiomas", "n_idiomas_audio", "n_categorias", "pct_con_logros", "pct_sitio_web", "pct_correo_soporte"]
    assert salida.index.is_monotonic_increasing
    pd.testing.assert_frame_equal(entrada, copia)


def test_excluye_fechas_invalidas_precio_extremo_no_juegos_y_posteriores():
    salida = auditarPreEstrella(crearDfMini())
    assert 2025 not in salida.index
    # El registro de 2024 con precio 107500 se excluye, dejando juego 9 y 12.
    assert salida.loc[2024, "precio_mediano"] == pytest.approx(9.99)
    # Utilities de 2021 no se considera un juego.
    assert salida.loc[2021, "precio_mediano"] == pytest.approx(9.99)


def test_gratis_logros_sitio_y_correo_por_cohorte():
    salida = auditarPreEstrella(crearDfMini())
    assert salida.loc[2022, "pct_gratis"] == 100
    assert salida.loc[2022, "precio_mediano"] == 0
    assert salida.loc[2022, "pct_con_logros"] == 100
    assert salida.loc[2018, "pct_sitio_web"] == 100
    assert salida.loc[2018, "pct_correo_soporte"] == 100


def test_deduplicacion_categorias_e_idiomas_audio_desconocido():
    entrada = crearDfMini()
    entrada.loc[entrada.app_id == 1, "categories"] = '["Single-player", "Single-player", "Steam Trading Cards"]'
    entrada.loc[entrada.app_id == 1, "supported_languages"] = '["English", "English", "Spanish - Spain"]'
    salida = auditarPreEstrella(entrada)
    assert salida.loc[2018, "n_categorias"] == 1
    assert salida.loc[2018, "n_idiomas"] == 2
    assert salida.loc[2018, "n_idiomas_audio"] == 0
    # Si se desconoce el audio, no se interpreta como cero.
    entrada.loc[entrada.app_id == 1, "full_audio_languages"] = None
    salida = auditarPreEstrella(entrada)
    assert np.isnan(salida.loc[2018, "n_idiomas_audio"])


def test_html_y_booleanos_texto():
    entrada = crearDfMini()
    entrada.loc[entrada.app_id == 1, "supported_languages"] = '["English<strong>*</strong>, French<br><strong>*</strong>languages with full audio support"]'
    entrada.loc[entrada.app_id == 1, "full_audio_languages"] = None
    # Convertimos ambas columnas a object para permitir textos
    entrada["has_website"] = entrada["has_website"].astype(object)
    entrada["has_support_email"] = entrada["has_support_email"].astype(object)

    # Probamos que la función interprete booleanos como texto
    entrada.loc[entrada.app_id == 1, "has_website"] = "False"
    entrada.loc[entrada.app_id == 1, "has_support_email"] = "True"
    salida = auditarPreEstrella(entrada)
    assert salida.loc[2018, "n_idiomas"] == 2
    assert salida.loc[2018, "n_idiomas_audio"] == 1
    assert salida.loc[2018, "pct_sitio_web"] == 0
    assert salida.loc[2018, "pct_correo_soporte"] == 100


def test_faltantes_obligatorios_errores_claros():
    with pytest.raises(ValueError, match="faltan columnas"):
        auditarPreEstrella(pd.DataFrame({"release_date": ["2024-01-01"]}))
