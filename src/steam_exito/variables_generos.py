"""Géneros y categorías (D-005) y filtro de no-juegos. Responsable: Luis. Issues: S1-04, S1-05.

Usa SIEMPRE ``parsers.aLista`` para leer las columnas (maneja los dos formatos).
"""

import re
from collections import Counter

import pandas as pd

from steam_exito import config
from steam_exito.parsers import aLista
from steam_exito.contrato import bloqueVariables, pasoLimpieza


# Función para normalización de géneros

def _normalizarGeneros(valor) -> set:
    """Interpreta los géneros, normaliza traducciones y elimina duplicados."""

    return {
        config.MAPA_GENEROS_TRADUCIDOS.get(genero, genero)
        for genero in aLista(valor)
    }



# S1-04: Filtro de no juegos


@pasoLimpieza("no_juegos")
def quitarNoJuegos(df: pd.DataFrame) -> pd.DataFrame:
    """Elimina títulos que no son videojuegos (son ~1,555).

    Regla (validada en el EDA): normaliza géneros con ``config.MAPA_GENEROS_TRADUCIDOS``, IGNORA las
    etiquetas de marketing y de aviso, y elimina el juego si los géneros restantes existen y TODOS
    están en ``config.GENEROS_NO_JUEGO``. Juegos sin género (lista vacía) NO se eliminan. Issue: S1-04.
    """

    # Normalizar los géneros de cada registro

    generos = pd.Series(
        [_normalizarGeneros(v) for v in df["genres"]],
        index=df.index,
        dtype=object
    )

    # Obtener las clasificaciones definidas en config.py
    generosNoJuego = set(config.GENEROS_NO_JUEGO)

    etiquetasIgnorar = (
        set(config.ETIQUETAS_MARKETING)
        | set(config.AVISO_CONTENIDO)
    )

    # Determinar si un registro corresponde a un no-juego
    def esNoJuego(listaGeneros):

        # Ignorar las etiquetas de marketing y avisos
        generosRelevantes = listaGeneros - etiquetasIgnorar

        # Eliminar únicamente cuando existen géneros relevantes
        # y todos pertenecen a GENEROS_NO_JUEGO
        return (
            bool(generosRelevantes)
            and generosRelevantes.issubset(generosNoJuego)
        )

    # Construir máscara booleana
    mascaraNoJuegos = generos.map(esNoJuego).astype(bool)

    # Conservar los registros válidos sin modificar la entrada
    resultado = df.loc[~mascaraNoJuegos].copy()

    return resultado



# S1-04: Ingeniería de variables de géneros


@bloqueVariables("gen_")
def variablesGeneros(df: pd.DataFrame) -> pd.DataFrame:
    """Multi-hot de géneros, separando marketing de género (D-005).

    - ``gen_<Genero>`` para cada uno de ``config.GENEROS_JUEGO`` (0/1).
    - ``gen_mkt_Indie``, ``gen_mkt_EarlyAccess``, ``gen_mkt_FreeToPlay`` (``config.ETIQUETAS_MARKETING``).
    - ``gen_aviso_maduro``: algún valor de ``config.AVISO_CONTENIDO``.
    - ``gen_n_generos``: número de géneros presentes entre los 9 definidos en
      ``config.GENEROS_JUEGO`` (sin marketing ni aviso).
    - ``gen_sin_dato``: lista de géneros vacía.
    Issue: S1-04.
    """

    # Normalizar los géneros de cada registro

    generos = pd.Series(
        [_normalizarGeneros(v) for v in df["genres"]],
        index=df.index,
        dtype=object
    )

    # Obtener las clasificaciones oficiales
    generosJuego = set(config.GENEROS_JUEGO)
    avisosContenido = set(config.AVISO_CONTENIDO)

    # Diccionario para almacenar las variables generadas
    columnas = {}


    # Multi-hot de géneros de videojuegos


    for genero in config.GENEROS_JUEGO:

        nombre = f"gen_{genero.replace(' ', '_')}"

        columnas[nombre] = [
            int(genero in lista)
            for lista in generos
        ]


    # Indicadores de marketing


    for etiqueta in config.ETIQUETAS_MARKETING:

        nombre = "gen_mkt_" + "".join(etiqueta.split())

        columnas[nombre] = [
            int(etiqueta in lista)
            for lista in generos
        ]


    # Indicador de contenido maduro


    columnas["gen_aviso_maduro"] = [
        int(bool(lista & avisosContenido))
        for lista in generos
    ]


    # Número de géneros de videojuegos


    columnas["gen_n_generos"] = [
        len(lista & generosJuego)
        for lista in generos
    ]


    # Indicador de ausencia de información


    columnas["gen_sin_dato"] = [
        int(len(lista) == 0)
        for lista in generos
    ]


    # Construir DataFrame indexado por app_id


    resultado = pd.DataFrame(
        columnas,
        index=pd.Index(df["app_id"], name="app_id"),
        dtype="int32"
    )

    return resultado



# S1-05: Variables categóricas


@bloqueVariables("cat_")
def variablesCategorias(df: pd.DataFrame, frecuenciaMinima: float = 0.01) -> pd.DataFrame:
    """Multi-hot de categorías de Steam que aparecen en >= ``frecuenciaMinima`` de los juegos.

    - ``cat_<nombre>`` por categoría frecuente (excluye ``config.CATEGORIAS_EXCLUIR``).
    - ``cat_n_otras``: número de categorías raras que se agruparon; ``cat_n_total``.
    - NO usar el formato original (texto o diccionario) como variable: es un artefacto del año.
    Issue: S1-05.
    """

    # Validar el parámetro de frecuencia mínima
    if not 0 <= frecuenciaMinima <= 1:
        raise ValueError(
            "frecuenciaMinima debe estar entre 0 y 1."
        )

    # Obtener las categorías excluidas en config.py
    categoriasExcluir = set(config.CATEGORIAS_EXCLUIR)

    # Interpretar las categorías y eliminar las excluidas
    categorias = pd.Series(
        [
            set(aLista(valor)) - categoriasExcluir
            for valor in df["categories"]
        ],
        index=df.index,
        dtype=object
    )

    # Calcular la frecuencia absoluta de cada categoría
    conteos = Counter(
        categoria
        for lista in categorias
        for categoria in lista
    )

    totalJuegos = len(df)

    # Identificar las categorías que cumplen la frecuencia mínima
    categoriasFrecuentes = {
        categoria
        for categoria, conteo in conteos.items()
        if totalJuegos > 0
        and conteo / totalJuegos >= frecuenciaMinima
    }

    # Crear un diccionario para almacenar las variables generadas
    columnas = {}

    # Aplicar multi-hot encoding a las categorías frecuentes
    for categoria in sorted(categoriasFrecuentes):

        nombre = re.sub(
            r"[^\w]+", "_", categoria
        ).strip("_").lower()

        nombre = f"cat_{nombre}"

        # Evitar nombres de columnas duplicados
        if nombre in columnas or nombre in {
            "cat_n_otras",
            "cat_n_total"
        }:
            raise ValueError(
                f"Nombre de columna duplicado: {nombre}"
            )

        columnas[nombre] = [
            int(categoria in lista)
            for lista in categorias
        ]

    # Contabilizar las categorías poco frecuentes por juego
    columnas["cat_n_otras"] = [
        len(lista - categoriasFrecuentes)
        for lista in categorias
    ]

    # Contabilizar el total de categorías válidas por juego
    columnas["cat_n_total"] = [
        len(lista)
        for lista in categorias
    ]

    # Construir el DataFrame indexado por app_id
    resultado = pd.DataFrame(
        columnas,
        index=pd.Index(df["app_id"], name="app_id"),
        dtype="int32"
    )

    return resultado