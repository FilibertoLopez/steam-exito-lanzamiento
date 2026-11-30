"""Pruebas unitarias de géneros y filtro de no-juegos.

Responsable: Luis.
Issue: S1-04.
"""

import pandas as pd

from tests.datos_mini import crearDfMini

from steam_exito.variables_generos import (
    quitarNoJuegos,
    variablesGeneros
)



# S1-04: Prueba de filtros de no-juegos


def test_quitarNoJuegos():

    df = pd.DataFrame({
        "app_id": [1, 2, 3, 4, 5, 6, 7, 8],
        "genres": [
            ["Action"],
            ["Utilities"],
            ["Utilities", "Indie"],
            ["Action", "Utilities"],
            [],
            ["Aventura"],
            ["Audio Production", "Gore"],
            ["Indie"]
        ]
    })

    resultado = quitarNoJuegos(df)

    # Comprobar que se eliminaron los registros correctos
    assert set(resultado["app_id"]) == {1, 4, 5, 6, 8}

    # Comprobar el número de registros eliminados
    assert len(df) - len(resultado) == 3

    # Comprobar que no existen identificadores duplicados
    assert resultado["app_id"].is_unique



# S1-04: Pruebas de variables de generos


def test_variablesGeneros():

    df = pd.DataFrame({
        "app_id": [1, 2, 3, 4, 5],
        "genres": [
            ["Action", "RPG", "Indie"],
            ["Aventura", "Early Access"],
            ["Simulation", "Free To Play", "Gore"],
            [],
            ["Utilities", "Indie"]
        ]
    })

    resultado = variablesGeneros(df)

    # Validar dimensiones
    assert resultado.shape == (5, 15)

    # Validar índice
    assert resultado.index.name == "app_id"
    assert resultado.index.tolist() == [1, 2, 3, 4, 5]

    # Validar géneros de videojuegos
    assert resultado.loc[1, "gen_Action"] == 1
    assert resultado.loc[1, "gen_RPG"] == 1

    # Validar normalización de traducciones
    assert resultado.loc[2, "gen_Adventure"] == 1

    # Validar etiquetas de marketing
    assert resultado.loc[1, "gen_mkt_Indie"] == 1
    assert resultado.loc[2, "gen_mkt_EarlyAccess"] == 1
    assert resultado.loc[3, "gen_mkt_FreeToPlay"] == 1

    # Validar aviso de contenido maduro
    assert resultado.loc[3, "gen_aviso_maduro"] == 1
    assert resultado.loc[1, "gen_aviso_maduro"] == 0

    # Validar conteo de géneros
    assert resultado.loc[1, "gen_n_generos"] == 2
    assert resultado.loc[2, "gen_n_generos"] == 1
    assert resultado.loc[3, "gen_n_generos"] == 1
    assert resultado.loc[5, "gen_n_generos"] == 0

    # Validar ausencia de información
    assert resultado.loc[4, "gen_sin_dato"] == 1
    assert resultado.loc[1, "gen_sin_dato"] == 0

    # Validar prefijos
    assert all(
        columna.startswith("gen_")
        for columna in resultado.columns
    )



# Prueba de diferentes formatos de almacenamiento


def test_formatosGeneros():

    df = pd.DataFrame({
        "app_id": [1, 2, 3],
        "genres": [
            ["Action", "Indie"],
            "['Action', 'Indie']",
            [
                {"id": "1", "description": "Action"},
                {"id": "23", "description": "Indie"}
            ]
        ]
    })

    resultado = variablesGeneros(df)

    # Los tres formatos deben producir las mismas variables
    assert resultado.loc[1].equals(resultado.loc[2])
    assert resultado.loc[1].equals(resultado.loc[3])



# Prueba de no modificación del DataFrame original


def test_noModificarEntrada():

    df = pd.DataFrame({
        "app_id": [1, 2, 3],
        "genres": [
            "['Action']",
            "['Utilities']",
            "['Indie']"
        ]
    })

    original = df.copy(deep=True)

    quitarNoJuegos(df)
    variablesGeneros(df)

    pd.testing.assert_frame_equal(df, original)



# Prueba de duplicados y valores faltantes


def test_generosDuplicadosYNulos():

    df = pd.DataFrame({
        "app_id": [1, 2, 3],
        "genres": [
            ["Adventure", "Aventura", "Adventure"],
            None,
            []
        ]
    })

    resultado = variablesGeneros(df)

    # Un género traducido y repetido debe contar una sola vez
    assert resultado.loc[1, "gen_n_generos"] == 1

    # Validar valores faltantes
    assert resultado.loc[2, "gen_sin_dato"] == 1
    assert resultado.loc[3, "gen_sin_dato"] == 1

    
# S1-04: Pruebas con los dastos oficiales del equipo


def test_quitarNoJuegosDatosMini():
    """Valida el filtro utilizando los datos de juguete del equipo."""

    df = crearDfMini()

    resultado = quitarNoJuegos(df)

    # Validar número de registros
    assert len(df) == 12
    assert len(resultado) == 11

    # Validar que únicamente se eliminó el no-juego
    assert set(df["app_id"]) - set(resultado["app_id"]) == {10}

    # Conservar el juego sin información de género
    assert 9 in resultado["app_id"].values

    # Conservar las columnas originales
    assert resultado.columns.tolist() == df.columns.tolist()

    # Validar identificadores únicos
    assert resultado["app_id"].is_unique


def test_variablesGenerosDatosMini():
    """Valida las variables de géneros con los datos del equipo."""

    df = crearDfMini()

    dfLimpio = quitarNoJuegos(df)

    resultado = variablesGeneros(dfLimpio)

    # Validar dimensiones
    assert resultado.shape == (11, 15)

    # Validar índice
    assert resultado.index.name == "app_id"
    assert resultado.index.is_unique

    assert resultado.index.tolist() == dfLimpio["app_id"].tolist()

    # Validar codificación de géneros y marketing
    assert resultado.loc[1, "gen_Action"] == 1
    assert resultado.loc[1, "gen_mkt_Indie"] == 1
    assert resultado.loc[1, "gen_n_generos"] == 1

    # Validar equivalencia entre formatos
    assert resultado.loc[1].equals(resultado.loc[4])

    # Validar juego sin información de géneros
    assert resultado.loc[9, "gen_sin_dato"] == 1
    assert resultado.loc[9, "gen_n_generos"] == 0

    # Validar que el no-juego no esté presente
    assert 10 not in resultado.index

    # Validar ausencia de valores nulos
    assert resultado.isna().sum().sum() == 0

def test_generosConDtypeString():
    """El parquet congelado guarda genres como texto de pandas (dtype string)."""

    df = pd.DataFrame({
        "app_id": [1, 2, 3],
        "genres": pd.Series(
            ['["Action", "Indie"]', '["Utilities"]', "[]"],
            dtype="string"
        ),
    })

    resultado = quitarNoJuegos(df)
    assert set(resultado["app_id"]) == {1, 3}

    variables = variablesGeneros(resultado)
    assert variables.loc[1, "gen_Action"] == 1
    assert variables.loc[1, "gen_mkt_Indie"] == 1
    assert variables.loc[3, "gen_sin_dato"] == 1
