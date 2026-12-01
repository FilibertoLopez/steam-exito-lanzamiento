"""Idiomas. Responsable: Luis. Issue: S1-06 (incluye el acuerdo A-007)."""

import re
import html
import unicodedata

import numpy as np
import pandas as pd

from steam_exito.contrato import bloqueVariables
from steam_exito.parsers import idiomasYAudio


# equivalencias identificadas durante el análisis exploratorio
MAPA_IDIOMAS = {
    "Allemand": "German",
    "Anglais": "English",
    "Français": "French",
    "Russe": "Russian",
    "Espagnol": "Spanish",
    "Chinois simplifié": "Simplified Chinese",
    "Chineză simplificată": "Simplified Chinese",
    "Chineză tradițională": "Traditional Chinese",
    "Coréen": "Korean",
    "Inglés": "English",
    "Japonais": "Japanese",
    "Polonais": "Polish",
    "Portugais du Brésil": "Portuguese",
    "Ukrainien": "Ukrainian",
    "スペイン語": "Spanish",
    "ロシア語": "Russian",
    "中国語（簡体字）": "Simplified Chinese",
    "日本語": "Japanese",
    "英語": "English",
    "#lang_slovakian": "Slovak",
    "Kiche": "K'iche'"
}


def _decodificarHtml(valor):
    """Decodifica texto con entidades HTML anidadas."""

    if not isinstance(valor, str):
        return valor

    texto = valor

    for _ in range(8):
        nuevo = html.unescape(texto)

        if nuevo == texto:
            break

        texto = nuevo

    return texto


def _normalizarEtiqueta(etiqueta):
    """Normaliza una etiqueta y devuelve sus idiomas base."""

    texto = unicodedata.normalize("NFC", etiqueta)

    # decodificar entidades html
    texto = _decodificarHtml(texto)

    # eliminar etiquetas html
    texto = re.sub(r"<br\s*/?>", "\n", texto, flags=re.I)
    texto = re.sub(r"<[^>]+>", "", texto)

    # eliminar residuos de formato
    texto = texto.replace("b*/b", "").replace("*", "")

    texto = re.sub(
        r"languages with full audio support",
        "",
        texto,
        flags=re.I
    )

    texto = re.sub(
        r"\s*\((?:full audio|all with full audio support|text only)\)",
        "",
        texto,
        flags=re.I
    )

    # corregir idiomas concatenados identificados en el eda
    texto = texto.replace(
        "English Dutch  English",
        "English\nDutch"
    )

    idiomas = set()

    # separar idiomas almacenados con saltos de línea
    for parte in texto.splitlines():

        # obtener el idioma base
        nombre = parte.split(" - ")[0].strip()
        nombre = nombre.rstrip(";").strip()

        # normalizar traducciones y variantes
        if nombre:
            idiomas.add(
                MAPA_IDIOMAS.get(nombre, nombre)
            )

    return idiomas


def _normalizarIdiomas(lista):
    """Normaliza una lista de idiomas y elimina duplicados."""

    resultado = set()

    for idioma in lista:
        resultado.update(
            _normalizarEtiqueta(idioma)
        )

    return resultado


def _procesarIdiomas(soportados, audioCompleto):
    """Interpreta y normaliza los idiomas soportados y el doblaje."""

    # decodificar antes de utilizar el parser oficial
    soportados = _decodificarHtml(soportados)
    audioCompleto = _decodificarHtml(audioCompleto)

    idiomas, audio = idiomasYAudio(
        soportados,
        audioCompleto
    )

    # normalizar los idiomas soportados
    idiomas = _normalizarIdiomas(idiomas)

    # recuperar el doblaje cuando todos los idiomas lo tienen
    if audio is None and isinstance(soportados, str):

        if "(all with full audio support)" in soportados.lower():
            audio = list(idiomas)

    # conservar la distinción entre audio desconocido y vacío
    audio = (
        None
        if audio is None
        else _normalizarIdiomas(audio)
    )

    return idiomas, audio


@bloqueVariables("idi_")
def variablesIdiomas(df: pd.DataFrame) -> pd.DataFrame:
    """Columnas esperadas. Usa ``parsers.idiomasYAudio`` (resuelve los formatos HTML y de texto):

    - ``idi_n_idiomas``: idiomas base distintos (lo anterior a ' - ': 'Portuguese - Brazil' = 'Portuguese').
    - ``idi_n_audio``: idiomas con doblaje completo; NaN si no se sabe (``audio is None``).
    - ``idi_tiene_ingles``, ``idi_tiene_espanol``, ``idi_tiene_chino``, ``idi_tiene_ruso``.
    - ``idi_sin_dato``: ``supported_languages`` vacío (relleno 0 idiomas + este indicador).

    Se entrega con el análisis de dispersión idiomas vs. proporción positiva (A-007); el EDA ya indica
    una asociación débil una vez descontada la cohorte.
    """

    # interpretar y normalizar los idiomas
    pares = [
        _procesarIdiomas(soportados, audio)
        for soportados, audio in zip(
            df["supported_languages"],
            df["full_audio_languages"]
        )
    ]

    listasIdiomas = [par[0] for par in pares]
    listasAudio = [par[1] for par in pares]

    # generar las variables del bloque
    columnas = {

        "idi_n_idiomas": [
            len(lista)
            for lista in listasIdiomas
        ],

        "idi_n_audio": [
            np.nan if lista is None else len(lista)
            for lista in listasAudio
        ],

        "idi_tiene_ingles": [
            int("English" in lista)
            for lista in listasIdiomas
        ],

        "idi_tiene_espanol": [
            int("Spanish" in lista)
            for lista in listasIdiomas
        ],

        "idi_tiene_chino": [
            int(bool(lista & {
                "Chinese",
                "Simplified Chinese",
                "Traditional Chinese"
            }))
            for lista in listasIdiomas
        ],

        "idi_tiene_ruso": [
            int("Russian" in lista)
            for lista in listasIdiomas
        ],

        "idi_sin_dato": [
            int(len(lista) == 0)
            for lista in listasIdiomas
        ]
    }

    # construir el dataframe indexado por app_id
    resultado = pd.DataFrame(
        columnas,
        index=pd.Index(
            df["app_id"],
            name="app_id"
        )
    )

    return resultado