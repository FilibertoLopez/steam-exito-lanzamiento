"""Variable objetivo y definición de la muestra. Responsable: Alejandra. Issues: S1-10 a S1-12."""
import numpy as np
import pandas as pd

from steam_exito import config
from steam_exito.contrato import bloqueVariables, pasoLimpieza


def _agruparCohortes(anio: pd.Series) -> pd.Series:
    """Agrupa los años iniciales con pocos juegos en una sola cohorte "<= año" (como el EDA 02b).
    Un año es "pequeño" si tiene menos de `config.COHORTE_MIN_JUEGOS` juegos REGISTRADOS (con fecha
    válida), no solo los elegibles por umbral de reseñas. El criterio sirve para agrupar años con poco
    catálogo y mantiene la cohorte independiente del umbral y de los datos de reseñas: depende solo de
    la fecha. Se agrupan todos los años anteriores al primer año que alcanza el mínimo; con los datos
    congelados, 2008 = "<= 2008". Con umbral 30, 50 y 100 la frontera es la misma y cada cohorte no
    agrupada tiene al menos 194 juegos elegibles. Las fechas inválidas (NaN) no pertenecen a ninguna
    cohorte. La agrupación depende de la tabla recibida: en el pipeline se llama con la tabla limpia
    completa. No usa ningún valor del objetivo.
    """
    conteo = anio.value_counts().sort_index()
    grandes = conteo[conteo >= config.COHORTE_MIN_JUEGOS]
    if grandes.empty:                              # ningún año alcanza el mínimo: una sola cohorte
        return anio.where(anio.isna(), anio.max())
    primerGrande = grandes.index.min()
    return anio.where(anio >= primerGrande, primerGrande - 1).where(anio.notna())


@bloqueVariables("y_", permitirPost=True)
def construirObjetivo(df: pd.DataFrame, umbral: int = config.UMBRAL_RESENAS) -> pd.DataFrame:
    """Calcula TODAS las variantes del objetivo (decisión 0001 abierta). Índice app_id.

    - ``y_n_resenas``: positive + negative.
    - ``y_pct_pos``: positive / (positive + negative); NaN si no hay reseñas (nunca 0).
    - ``y_wilson_inf``: límite inferior del intervalo de Wilson al 95 % (``config.Z_WILSON``).
    - ``y_pct_cohorte``: percentil (0-1) de ``y_pct_pos`` dentro de su cohorte de lanzamiento (el año,
      con los años pequeños agrupados; ver ``_agruparCohortes``), calculado solo entre juegos con
      >= ``umbral`` reseñas.
    - ``y_bueno``: 1 si está en el cuartil superior de su cohorte (percentil > ``config.CUANTIL_BUENO``),
      0 si no; NaN si no elegible.
    Es el ÚNICO bloque que puede usar positive/negative. Un juego sin fecha válida no tiene cohorte.
    El año se usa solo para agrupar; nunca se devuelve como variable. Issue: S1-10.
    """
    indice = pd.Index(df["app_id"].to_numpy(), name="app_id")
    positivas = pd.Series(pd.to_numeric(df["positive"], errors="coerce").to_numpy(dtype=float), index=indice)
    negativas = pd.Series(pd.to_numeric(df["negative"], errors="coerce").to_numpy(dtype=float), index=indice)
    anio = pd.Series(pd.to_datetime(df["release_date"], errors="coerce").dt.year.to_numpy(dtype=float),
                     index=indice)

    nResenas = positivas + negativas
    n = nResenas.where(nResenas > 0)              # denominador: NaN si no hay reseñas
    pctPos = positivas / n

    # Límite inferior de Wilson: penaliza las proporciones calculadas con pocas reseñas.
    z2 = config.Z_WILSON ** 2
    centro = pctPos + z2 / (2 * n)
    margen = config.Z_WILSON * np.sqrt(pctPos * (1 - pctPos) / n + z2 / (4 * n ** 2))
    wilsonInf = (centro - margen) / (1 + z2 / n)

    # Percentil dentro de la cohorte, solo entre juegos elegibles (>= umbral reseñas).
    cohorte = _agruparCohortes(anio)
    elegible = (nResenas >= umbral) & pctPos.notna() & cohorte.notna()
    pctCohorte = pctPos.where(elegible).groupby(cohorte).rank(pct=True)
    bueno = (pctCohorte > config.CUANTIL_BUENO).astype(float).where(pctCohorte.notna())

    return pd.DataFrame({
        "y_n_resenas": nResenas,
        "y_pct_pos": pctPos,
        "y_wilson_inf": wilsonInf,
        "y_pct_cohorte": pctCohorte,
        "y_bueno": bueno,
    })


@pasoLimpieza("muestra")
def filtrarMuestra(df: pd.DataFrame, umbral: int = config.UMBRAL_RESENAS,
                   anioMax: int = config.ANIO_MAX, anioMin=config.ANIO_MIN) -> pd.DataFrame:
    """Filtra la tabla unificada a la muestra de modelado (D-002, D-008).

    Conserva juegos con ``y_n_resenas >= umbral`` y año de lanzamiento en [anioMin, anioMax]
    (anioMin=None = sin límite inferior). Sin pesos. Con el pipeline completo y los datos congelados
    debe dar 28,708 juegos. Issue: S1-11.
    """
    salida = df.copy()
    nResenas = pd.to_numeric(salida["y_n_resenas"], errors="coerce")
    fechas = pd.to_datetime(salida["release_date"], errors="coerce")
    anios = fechas.dt.year

    conserva = nResenas.notna() & nResenas.ge(umbral) & anios.notna()
    conserva &= anios.le(anioMax)
    if anioMin is not None:
        conserva &= anios.ge(anioMin)

    return salida.loc[conserva].copy()


def sensibilidadMuestra(df: pd.DataFrame, umbrales=config.UMBRALES_SENSIBILIDAD,
                        aniosMin=(None, config.ANIO_MIN_SENSIBILIDAD)) -> pd.DataFrame:
    """Resume la sensibilidad de la muestra a umbral de reseñas y año mínimo (A-003).

    Devuelve una fila por combinación, ordenada por umbral y luego por año mínimo (``"todo"``
    antes de los años), con las columnas ``umbral``, ``anio_min``, ``n_juegos``,
    ``pct_pos_media``, ``pct_pos_desv`` y ``pct_universo``. La media y la desviación muestral
    (ddof=1) se calculan sobre ``y_pct_pos`` de los juegos que devuelve ``filtrarMuestra``.
    ``pct_universo`` es el porcentaje de esos juegos respecto del universo de entrada con año de
    lanzamiento válido menor o igual a ``config.ANIO_MAX``, sin importar su número de reseñas.
    Una combinación vacía tiene cero juegos y NaN en media y desviación. La función no modifica
    la entrada ni registra pasos en la bitácora.
    """
    fechas = pd.to_datetime(df["release_date"], errors="coerce")
    universo = int((fechas.dt.year <= config.ANIO_MAX).sum())
    filas = []

    for umbral in sorted(umbrales):
        for anioMin in sorted(aniosMin, key=lambda anio: (anio is not None, anio)):
            # functools.wraps conserva la función original y evita registrar cada combinación.
            seleccion = filtrarMuestra.__wrapped__(
                df,
                umbral=umbral,
                anioMax=config.ANIO_MAX,
                anioMin=anioMin,
            )
            pctPos = pd.to_numeric(seleccion["y_pct_pos"], errors="coerce")
            nJuegos = len(seleccion)
            filas.append({
                "umbral": umbral,
                "anio_min": "todo" if anioMin is None else anioMin,
                "n_juegos": nJuegos,
                "pct_pos_media": pctPos.mean(),
                "pct_pos_desv": pctPos.std(),
                "pct_universo": nJuegos / universo * 100 if universo else np.nan,
            })

    return pd.DataFrame(
        filas,
        columns=[
            "umbral",
            "anio_min",
            "n_juegos",
            "pct_pos_media",
            "pct_pos_desv",
            "pct_universo",
        ],
    )
