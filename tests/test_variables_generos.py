"""Pruebas unitarias de géneros y filtro de no-juegos.

Responsable: Luis.
Issue: S1-04.
"""

import pandas as pd

from tests.datos_mini import crearDfMini

from steam_exito.variables_generos import (
    quitarNoJuegos,
    variablesGeneros,
    variablesCategorias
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


def test_variablesCategorias():
    """Comprueba la codificación multi-hot de categorías."""

    df = pd.DataFrame({
        "app_id": [1, 2, 3, 4],
        "categories": [
            ["Single-player", "Multi-player"],
            ["Single-player"],
            ["Multi-player"],
            []
        ]
    })

    resultado = variablesCategorias(df)

    # verificar dimensiones e índice
    assert resultado.shape == (4, 4)
    assert resultado.index.name == "app_id"
    assert resultado.index.tolist() == [1, 2, 3, 4]

    # verificar la codificación de categorías
    assert resultado.loc[1, "cat_single_player"] == 1
    assert resultado.loc[1, "cat_multi_player"] == 1
    assert resultado.loc[2, "cat_multi_player"] == 0

    # verificar el conteo de categorías
    assert resultado.loc[1, "cat_n_total"] == 2
    assert resultado.loc[4, "cat_n_total"] == 0
    assert resultado.loc[4, "cat_n_otras"] == 0


def test_frecuenciaMinimaCategorias():
    """Comprueba la selección de categorías frecuentes y raras."""

    df = pd.DataFrame({
        "app_id": range(1, 201),
        "categories": (
            [["Single-player", "Categoria rara"]]
            + [["Single-player", "Categoria limite"]] * 2
            + [["Single-player"]] * 197
        )
    })

    resultado = variablesCategorias(df)

    # la categoría rara aparece en el 0.5% de los juegos
    assert "cat_categoria_rara" not in resultado.columns

    # la categoría límite aparece exactamente en el 1%
    assert "cat_categoria_limite" in resultado.columns

    # verificar el conteo de categorías raras
    assert resultado.loc[1, "cat_n_otras"] == 1
    assert resultado.loc[2, "cat_n_otras"] == 0

    assert resultado.loc[1, "cat_n_total"] == 2


def test_excluirSteamTradingCards():
    """Comprueba la exclusión de Steam Trading Cards."""

    df = pd.DataFrame({
        "app_id": [1, 2, 3],
        "categories": [
            ["Single-player", "Steam Trading Cards"],
            ["Steam Trading Cards"],
            ["Multi-player"]
        ]
    })

    resultado = variablesCategorias(df)

    # verificar que no se genere una variable excluida
    assert "cat_steam_trading_cards" not in resultado.columns

    # verificar que tampoco se incluya en los conteos
    assert resultado.loc[1, "cat_n_total"] == 1
    assert resultado.loc[2, "cat_n_total"] == 0
    assert resultado.loc[2, "cat_n_otras"] == 0


def test_formatosCategorias():
    """Comprueba la equivalencia entre formatos de almacenamiento."""

    df = pd.DataFrame({
        "app_id": [1, 2, 3],
        "categories": [
            ["Single-player"],
            '["Single-player"]',
            '[{"id": 2, "description": "Single-player"}]'
        ]
    })

    resultado = variablesCategorias(df)

    assert resultado.loc[1].equals(resultado.loc[2])
    assert resultado.loc[1].equals(resultado.loc[3])


def test_categoriasDuplicadasYNulas():
    """Comprueba el tratamiento de duplicados y valores faltantes."""

    df = pd.DataFrame({
        "app_id": [1, 2, 3],
        "categories": [
            ["Single-player", "Single-player"],
            None,
            []
        ]
    })

    resultado = variablesCategorias(df)

    # una categoría repetida debe contabilizarse una sola vez
    assert resultado.loc[1, "cat_n_total"] == 1

    # verificar el tratamiento de valores faltantes
    assert resultado.loc[2, "cat_n_total"] == 0
    assert resultado.loc[3, "cat_n_total"] == 0

    assert resultado.isna().sum().sum() == 0


def test_variablesCategoriasDatosMini():
    """Comprueba las categorías con los datos oficiales del equipo."""

    df = crearDfMini()
    dfLimpio = quitarNoJuegos(df)

    resultado = variablesCategorias(dfLimpio)

    # verificar dimensiones e índice
    assert resultado.shape == (11, 4)
    assert resultado.index.name == "app_id"
    assert resultado.index.is_unique
    assert resultado.index.tolist() == dfLimpio["app_id"].tolist()

    # verificar las categorías presentes
    assert resultado.loc[1, "cat_single_player"] == 1
    assert resultado.loc[1, "cat_steam_achievements"] == 1

    assert resultado.loc[4, "cat_single_player"] == 1
    assert resultado.loc[4, "cat_steam_achievements"] == 0

    # verificar los conteos
    assert resultado.loc[1, "cat_n_total"] == 2
    assert resultado.loc[4, "cat_n_total"] == 1

    # verificar los prefijos y la ausencia de nulos
    assert all(c.startswith("cat_") for c in resultado.columns)
    assert resultado.isna().sum().sum() == 0


def test_categoriasNoModificarEntrada():
    """Comprueba que la función no modifique los datos originales."""

    df = crearDfMini()

    original = df.copy(deep=True)

    variablesCategorias(df)

    pd.testing.assert_frame_equal(df, original)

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

def test_categoriasConDtypeString():
    """Comprueba la compatibilidad con columnas de tipo string."""

    df = pd.DataFrame({
        "app_id": [1, 2, 3, 4],
        "categories": pd.Series(
            [
                '["Single-player", "Steam Trading Cards"]',
                '["Multi-player", "Multi-player"]',
                "[]",
                None
            ],
            dtype="string"
        )
    })

    resultado = variablesCategorias(df)

    # verificar dimensiones e índice
    assert resultado.shape == (4, 4)
    assert resultado.index.name == "app_id"
    assert resultado.index.tolist() == [1, 2, 3, 4]

    # verificar la codificación de categorías
    assert resultado.loc[1, "cat_single_player"] == 1
    assert resultado.loc[2, "cat_multi_player"] == 1

    # verificar la exclusión de Steam Trading Cards
    assert "cat_steam_trading_cards" not in resultado.columns

    # verificar los conteos y valores faltantes
    assert resultado.loc[1, "cat_n_total"] == 1
    assert resultado.loc[2, "cat_n_total"] == 1
    assert resultado.loc[3, "cat_n_total"] == 0
    assert resultado.loc[4, "cat_n_total"] == 0

    assert resultado.isna().sum().sum() == 0
