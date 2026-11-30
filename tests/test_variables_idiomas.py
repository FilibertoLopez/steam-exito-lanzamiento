"""Pruebas unitarias de idiomas.

Responsable: Luis.
Issue: S1-06.
"""

import json

import numpy as np
import pandas as pd

from tests.datos_mini import crearDfMini
from steam_exito.variables_idiomas import variablesIdiomas


def test_variablesIdiomasDatosMini():
    """Comprueba el contrato con los datos oficiales del equipo."""

    df = crearDfMini()

    resultado = variablesIdiomas(df)

    columnasEsperadas = {
        "idi_n_idiomas",
        "idi_n_audio",
        "idi_tiene_ingles",
        "idi_tiene_espanol",
        "idi_tiene_chino",
        "idi_tiene_ruso",
        "idi_sin_dato"
    }

    assert resultado.shape == (len(df), 7)
    assert resultado.index.name == "app_id"
    assert resultado.index.is_unique
    assert resultado.index.tolist() == df["app_id"].tolist()

    assert set(resultado.columns) == columnasEsperadas

    assert all(
        pd.api.types.is_numeric_dtype(resultado[columna])
        for columna in resultado.columns
    )

    assert not np.isinf(resultado.to_numpy(dtype=float)).any()

    assert resultado.drop(columns="idi_n_audio").notna().all().all()

    assert (resultado["idi_n_idiomas"] >= 0).all()
    assert (resultado["idi_n_audio"].dropna() >= 0).all()

    assert resultado["idi_sin_dato"].eq(
        resultado["idi_n_idiomas"].eq(0)
    ).all()


def test_normalizacionTraducciones():
    """Comprueba la normalización de idiomas traducidos."""

    df = pd.DataFrame({
        "app_id": [1],
        "supported_languages": [[
            "English",
            "Inglés",
            "Anglais",
            "英語",
            "Japonais",
            "Japanese",
            "日本語",
            "Russe",
            "Russian",
            "Espagnol"
        ]],
        "full_audio_languages": [[
            "Inglés",
            "English",
            "Japonais"
        ]]
    })

    resultado = variablesIdiomas(df)

    assert resultado.loc[1, "idi_n_idiomas"] == 4
    assert resultado.loc[1, "idi_n_audio"] == 2
    assert resultado.loc[1, "idi_tiene_ingles"] == 1
    assert resultado.loc[1, "idi_tiene_espanol"] == 1
    assert resultado.loc[1, "idi_tiene_ruso"] == 1
    assert resultado.loc[1, "idi_tiene_chino"] == 0


def test_variantesRegionales():
    """Comprueba la agrupación de variantes regionales."""

    df = pd.DataFrame({
        "app_id": [1],
        "supported_languages": [[
            "Spanish - Spain",
            "Spanish - Latin America",
            "Portuguese - Brazil",
            "Portuguese - Portugal",
            "English"
        ]],
        "full_audio_languages": [[
            "Spanish - Spain",
            "Spanish - Latin America"
        ]]
    })

    resultado = variablesIdiomas(df)

    assert resultado.loc[1, "idi_n_idiomas"] == 3
    assert resultado.loc[1, "idi_n_audio"] == 1
    assert resultado.loc[1, "idi_tiene_espanol"] == 1


def test_variantesChino():
    """Comprueba el tratamiento del chino simplificado y tradicional."""

    df = pd.DataFrame({
        "app_id": [1, 2, 3],
        "supported_languages": [
            ["Simplified Chinese", "Traditional Chinese"],
            ["Chineză simplificată", "Chinois simplifié"],
            ["English"]
        ],
        "full_audio_languages": [
            ["Traditional Chinese"],
            [],
            []
        ]
    })

    resultado = variablesIdiomas(df)

    assert resultado.loc[1, "idi_n_idiomas"] == 2
    assert resultado.loc[2, "idi_n_idiomas"] == 1

    assert resultado.loc[1, "idi_tiene_chino"] == 1
    assert resultado.loc[2, "idi_tiene_chino"] == 1
    assert resultado.loc[3, "idi_tiene_chino"] == 0


def test_formatosIdiomas():
    """Comprueba la equivalencia entre formatos de almacenamiento."""

    df = pd.DataFrame({
        "app_id": [1, 2, 3],
        "supported_languages": [
            ["English", "French"],
            '["English", "French"]',
            [
                {"description": "English"},
                {"description": "French"}
            ]
        ],
        "full_audio_languages": [
            ["English"],
            '["English"]',
            [{"description": "English"}]
        ]
    })

    resultado = variablesIdiomas(df)

    assert resultado.loc[1].equals(resultado.loc[2])
    assert resultado.loc[1].equals(resultado.loc[3])

    assert resultado.loc[1, "idi_n_idiomas"] == 2
    assert resultado.loc[1, "idi_n_audio"] == 1


def test_idiomasHtml():
    """Comprueba la recuperación de doblaje en formato HTML."""

    texto = (
        "English<strong>*</strong>, French, "
        "German<strong>*</strong>"
        "<br><strong>*</strong>"
        "languages with full audio support"
    )

    df = pd.DataFrame({
        "app_id": [1],
        "supported_languages": [json.dumps([texto])],
        "full_audio_languages": [None]
    })

    resultado = variablesIdiomas(df)

    assert resultado.loc[1, "idi_n_idiomas"] == 3
    assert resultado.loc[1, "idi_n_audio"] == 2
    assert resultado.loc[1, "idi_tiene_ingles"] == 1


def test_idiomasHtmlCodificado():
    """Comprueba la recuperación de HTML codificado varias veces."""

    texto = (
        "English&amp;lt;strong&amp;gt;*"
        "&amp;lt;/strong&amp;gt;, French"
    )

    df = pd.DataFrame({
        "app_id": [1],
        "supported_languages": [json.dumps([texto])],
        "full_audio_languages": [None]
    })

    resultado = variablesIdiomas(df)

    assert resultado.loc[1, "idi_n_idiomas"] == 2
    assert resultado.loc[1, "idi_n_audio"] == 1


def test_doblajeCompleto():
    """Comprueba la recuperación del doblaje en todos los idiomas."""

    df = pd.DataFrame({
        "app_id": [1],
        "supported_languages": [
            '["English, French, German (all with full audio support)"]'
        ],
        "full_audio_languages": [None]
    })

    resultado = variablesIdiomas(df)

    assert resultado.loc[1, "idi_n_idiomas"] == 3
    assert resultado.loc[1, "idi_n_audio"] == 3


def test_saltosLineaYFormato():
    """Comprueba errores de formato identificados en el dataset."""

    df = pd.DataFrame({
        "app_id": [1, 2, 3],
        "supported_languages": [
            ["English\r\nRussian\r\nSpanish - Spain"],
            ["English Dutch  English"],
            ["Englishb*/b", "German;", "#lang_slovakian"]
        ],
        "full_audio_languages": [
            [],
            [],
            []
        ]
    })

    resultado = variablesIdiomas(df)

    assert resultado.loc[1, "idi_n_idiomas"] == 3
    assert resultado.loc[1, "idi_tiene_ruso"] == 1
    assert resultado.loc[1, "idi_tiene_espanol"] == 1

    assert resultado.loc[2, "idi_n_idiomas"] == 2
    assert resultado.loc[3, "idi_n_idiomas"] == 3
    assert resultado.loc[3, "idi_tiene_ingles"] == 1


def test_idiomasConDtypeString():
    """Comprueba valores faltantes y compatibilidad con pandas 3."""

    df = pd.DataFrame({
        "app_id": [1, 2, 3, 4, 5],
        "supported_languages": pd.Series(
            [
                '["English", "Inglés", "Russian"]',
                '["French"]',
                "[]",
                None,
                '["Japanese"]'
            ],
            dtype="string"
        ),
        "full_audio_languages": pd.Series(
            [
                '["English", "Inglés"]',
                None,
                "[]",
                None,
                "[]"
            ],
            dtype="string"
        )
    })

    resultado = variablesIdiomas(df)

    assert resultado.shape == (5, 7)

    assert resultado.loc[1, "idi_n_idiomas"] == 2
    assert resultado.loc[1, "idi_n_audio"] == 1

    assert pd.isna(resultado.loc[2, "idi_n_audio"])
    assert resultado.loc[2, "idi_sin_dato"] == 0

    assert resultado.loc[3, "idi_n_idiomas"] == 0
    assert resultado.loc[3, "idi_n_audio"] == 0
    assert resultado.loc[3, "idi_sin_dato"] == 1

    assert resultado.loc[4, "idi_n_idiomas"] == 0
    assert pd.isna(resultado.loc[4, "idi_n_audio"])
    assert resultado.loc[4, "idi_sin_dato"] == 1

    assert resultado.loc[5, "idi_n_audio"] == 0

    columnasBinarias = [
        "idi_tiene_ingles",
        "idi_tiene_espanol",
        "idi_tiene_chino",
        "idi_tiene_ruso",
        "idi_sin_dato"
    ]

    assert resultado[columnasBinarias].isin([0, 1]).all().all()


def test_idiomasNoModificarEntrada():
    """Comprueba que no se modifique el DataFrame original."""

    df = crearDfMini()
    original = df.copy(deep=True)

    variablesIdiomas(df)

    pd.testing.assert_frame_equal(df, original)