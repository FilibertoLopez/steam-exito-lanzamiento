"""Historial de desarrolladores y publishers sin fuga. Responsable: Diana. Issues: S1-07, S1-08.

Regla de oro (A-004, D-006, D-009): para el juego J lanzado en la fecha F solo se puede usar
información de juegos lanzados antes de ``F - config.MESES_ANTIGUEDAD_HISTORIAL`` meses, porque
las reseñas de un juego reciente todavía no estaban maduras cuando salió J. Jamás se usa el
nombre del desarrollador como variable ni el valor del propio J.
El prototipo ``historialPrevio`` del notebook 02_eda.ipynb ya implementa la lógica vectorizada.
"""
import numpy as np
import pandas as pd

from steam_exito.parsers import aLista

from steam_exito import config
from steam_exito.contrato import bloqueVariables


@bloqueVariables("dev_")
def variablesDesarrollador(df: pd.DataFrame, mesesMinimos: int = config.MESES_ANTIGUEDAD_HISTORIAL,
                           umbralResenas: int = config.UMBRAL_RESENAS) -> pd.DataFrame:
    """Columnas esperadas (índice app_id). Con varios desarrolladores, agrega TODOS (no solo el primero).

    - ``dev_n_previos``: juegos del desarrollador lanzados antes de la fecha (máximo entre sus
      desarrolladores); los del mismo día no cuentan entre sí.
    - ``dev_n_previos_maduros``: de esos, los lanzados con >= ``mesesMinimos`` de anticipación.
    - ``dev_pct_pos_previo``: promedio de la proporción positiva de los previos maduros con
      >= ``umbralResenas`` reseñas; NaN si no hay.
    - ``dev_sin_historial``: indicador (cold start, sin previos maduros con calificación).
    - ``dev_n_juegos_total``: NO se permite (usa el futuro).
    Debe incluir una prueba que verifique que cambiar el pct_pos de un juego futuro no altera la
    variable de uno anterior.
    """
    # Copia de trabajo: el bloque no modifica el DataFrame recibido.
    columnas = ["app_id", "developers", "release_date", "positive", "negative"]
    faltantes = [c for c in columnas if c not in df.columns]
    if faltantes:
        raise ValueError(f"variablesDesarrollador: faltan columnas {faltantes}")

    base = df[columnas].copy()
    base["fecha"] = pd.to_datetime(base["release_date"], errors="coerce")
    positivos = pd.to_numeric(base["positive"], errors="coerce")
    negativos = pd.to_numeric(base["negative"], errors="coerce")
    base["n_resenas"] = positivos + negativos
    base["pct_pos"] = (positivos / base["n_resenas"]).where(base["n_resenas"] > 0)

    # Interpretar listas mediante el parser oficial (nunca split manual).
    # explode crea una fila por pareja (app_id, desarrollador).
    base["desarrollador"] = base["developers"].map(aLista)
    entidades = (base[["app_id", "fecha", "n_resenas", "pct_pos", "desarrollador"]]
                 .explode("desarrollador")
                 .dropna(subset=["desarrollador", "fecha"])
                 .drop_duplicates(["app_id", "desarrollador"])
                 .sort_values(["desarrollador", "fecha", "app_id"], kind="stable"))

    salida = pd.DataFrame(index=pd.Index(df["app_id"].to_numpy(), name="app_id"))
    salida["dev_n_previos"] = 0
    salida["dev_n_previos_maduros"] = 0
    salida["dev_pct_pos_previo"] = np.nan
    salida["dev_sin_historial"] = True
    if entidades.empty:
        return salida

    # Para cada juego, un antecedente es maduro si su fecha es <= fecha actual - mesesMinimos.
    # Las búsquedas en arrays ordenados impiden incluir juegos futuros o del mismo día.
    mesesMinimos = int(mesesMinimos)
    umbralResenas = int(umbralResenas)
    if mesesMinimos < 0 or umbralResenas < 0:
        raise ValueError("mesesMinimos y umbralResenas deben ser no negativos")
    entidades["fecha_limite"] = entidades["fecha"] - pd.DateOffset(months=mesesMinimos)
    entidades["elegible"] = (entidades["n_resenas"].ge(umbralResenas)
                              & entidades["pct_pos"].notna())
    entidades["valor"] = entidades["pct_pos"].where(entidades["elegible"], 0.0)

    # Las entidades con un único lanzamiento no pueden aportar antecedentes.
    repetidos = entidades[entidades.groupby("desarrollador")["app_id"].transform("size") > 1]
    parciales = []
    for _, grupo in repetidos.groupby("desarrollador", sort=False):
        fechas = grupo["fecha"].to_numpy(dtype="datetime64[ns]")
        limites = grupo["fecha_limite"].to_numpy(dtype="datetime64[ns]")
        elegibles = grupo["elegible"].to_numpy(dtype=np.int64)
        valores = grupo["valor"].to_numpy(dtype=float)
        acumulado_n = np.r_[0, np.cumsum(elegibles)]
        acumulado_pct = np.r_[0.0, np.cumsum(valores)]
        anterior = np.searchsorted(fechas, fechas, side="left")
        # Con 0 meses seguimos excluyendo el mismo día.
        lado = "right" if mesesMinimos > 0 else "left"
        maduro = np.searchsorted(fechas, limites, side=lado)
        parciales.append(pd.DataFrame({
            "app_id": grupo["app_id"].to_numpy(),
            "n_prev": anterior,
            "n_cal": acumulado_n[maduro],
            "suma": acumulado_pct[maduro],
        }))

    if parciales:
        historial = (pd.concat(parciales, ignore_index=True)
                     .groupby("app_id", sort=False)
                     .agg(n_prev=("n_prev", "max"),
                          n_cal=("n_cal", "sum"), suma=("suma", "sum")))
        salida["dev_n_previos"] = historial["n_prev"].reindex(salida.index).fillna(0).astype("int64")
        salida["dev_n_previos_maduros"] = historial["n_cal"].reindex(salida.index).fillna(0).astype("int64")
        salida["dev_pct_pos_previo"] = ((historial["suma"] / historial["n_cal"])
                                       .where(historial["n_cal"] > 0).reindex(salida.index))
        salida["dev_sin_historial"] = salida["dev_n_previos_maduros"].eq(0)
    return salida


@bloqueVariables("pub_")
def variablesPublisher(df: pd.DataFrame, mesesMinimos: int = config.MESES_ANTIGUEDAD_HISTORIAL,
                       umbralResenas: int = config.UMBRAL_RESENAS) -> pd.DataFrame:
    """Mismas reglas que ``variablesDesarrollador`` para ``publishers`` (prefijo ``pub_``) más:

    - ``pub_es_autopublicado``: algún desarrollador es también publisher (booleano).
    - ``pub_n_publicados_previos``: juegos previos del publisher.
    Control del efecto "fama" (D-009). Issue: S1-08.
    """
    raise NotImplementedError("Pendiente: Diana (S1-08)")
