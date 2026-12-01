"""Auditoría descriptiva de variables Pre* (D-010). Responsable: Diana · S1-09.

Los valores pueden provenir de la fecha de descarga, no necesariamente del
lanzamiento. La tabla permite observar diferencias entre cohortes.
"""
import numpy as np
import pandas as pd

from steam_exito import config, parsers


_DEF_COLUMNAS = (
    "release_date", "price", "categories", "achievements",
    "supported_languages", "full_audio_languages", "has_website", "has_support_email",
)


def _indicadorBooleano(serie: pd.Series) -> pd.Series:
    """Interpreta indicadores booleanos sin tratar el texto 'False' como True."""
    salida = parsers.aBooleano(serie)
    return salida.fillna(False).astype(bool)


def _esNoJuego(valor) -> bool:
    """Aplica D-005 cuando la auditoría recibe la base todavía sin limpiar."""
    etiquetas = [config.MAPA_GENEROS_TRADUCIDOS.get(g, g) for g in parsers.aLista(valor)]
    ignorar = set(config.ETIQUETAS_MARKETING) | set(config.AVISO_CONTENIDO)
    nucleo = [g for g in etiquetas if g not in ignorar]
    return bool(nucleo) and all(g in config.GENEROS_NO_JUEGO for g in nucleo)


def auditarPreEstrella(df: pd.DataFrame) -> pd.DataFrame:
    """Resume por año las variables Pre* según el prototipo del EDA unificado, §8.

    Devuelve un DataFrame con índice `anio` y columnas:
    precio_mediano, pct_gratis, n_idiomas, n_idiomas_audio, n_categorias,
    pct_con_logros, pct_sitio_web, pct_correo_soporte.

    Usa juegos con fecha válida hasta `config.ANIO_MAX`, excluye precios mayores
    a `config.PRECIO_MAX_VALIDO` y registros no-juego si existe `genres`.
    Cuenta idiomas únicos (base antes de ' - ') y separa audio de idiomas
    desconocidos. Los porcentajes se expresan entre 0 y 100; los promedios
    de idiomas omiten registros sin información y el promedio de audio omite
    registros con dato de audio desconocido. Una lista vacía de audio válida
    equivale a cero. No cambia la entrada ni escribe archivos.
    """
    faltantes = [c for c in _DEF_COLUMNAS if c not in df.columns]
    if faltantes:
        raise ValueError(f"auditarPreEstrella: faltan columnas {faltantes}")

    datos = df.loc[:, list(_DEF_COLUMNAS) + (["genres"] if "genres" in df.columns else [])].copy()
    datos["fecha"] = pd.to_datetime(datos["release_date"], errors="coerce")
    datos["precio"] = pd.to_numeric(datos["price"], errors="coerce")
    valido = datos["fecha"].notna() & datos["fecha"].dt.year.le(config.ANIO_MAX)
    if config.ANIO_MIN is not None:
        valido &= datos["fecha"].dt.year.ge(config.ANIO_MIN)
    valido &= ~(datos["precio"] > config.PRECIO_MAX_VALIDO)
    if "genres" in datos:
        valido &= ~datos["genres"].map(_esNoJuego)
    datos = datos.loc[valido].copy()

    nombres = ["precio_mediano", "pct_gratis", "n_idiomas", "n_idiomas_audio",
               "n_categorias", "pct_con_logros", "pct_sitio_web", "pct_correo_soporte"]
    if datos.empty:
        return pd.DataFrame(columns=nombres, index=pd.Index([], name="anio", dtype=int))

    datos["anio"] = datos["fecha"].dt.year.astype(int)
    datos["es_gratis"] = datos["precio"].eq(0) & datos["precio"].notna()
    datos["tiene_logros"] = pd.to_numeric(datos["achievements"], errors="coerce").fillna(0).gt(0)
    datos["sitio"] = _indicadorBooleano(datos["has_website"])
    datos["correo"] = _indicadorBooleano(datos["has_support_email"])
    excluidas = set(config.CATEGORIAS_EXCLUIR)
    datos["n_cat"] = datos["categories"].map(lambda v: len([c for c in parsers.aLista(v) if c not in excluidas]))

    pares = [parsers.idiomasYAudio(s, a) for s, a in zip(datos["supported_languages"], datos["full_audio_languages"])]
    base = lambda lista: {s.split(" - ")[0].strip() for s in lista}
    datos["n_idi"] = [float(len(base(idi))) if idi else np.nan for idi, _ in pares]
    datos["n_audio"] = [np.nan if aud is None else float(len(base(aud))) for _, aud in pares]

    tabla = datos.groupby("anio").agg(
        precio_mediano=("precio", "median"),
        pct_gratis=("es_gratis", lambda s: 100 * s.mean()),
        n_idiomas=("n_idi", "mean"),
        n_idiomas_audio=("n_audio", "mean"),
        n_categorias=("n_cat", "mean"),
        pct_con_logros=("tiene_logros", lambda s: 100 * s.mean()),
        pct_sitio_web=("sitio", lambda s: 100 * s.mean()),
        pct_correo_soporte=("correo", lambda s: 100 * s.mean()),
    )
    return tabla[nombres].sort_index()
