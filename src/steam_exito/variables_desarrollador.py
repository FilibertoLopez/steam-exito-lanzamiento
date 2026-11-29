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
    - ``dev_n_previos_maduros``: juegos anteriores **únicos por app_id**, lanzados con
      >= ``mesesMinimos`` de anticipación y >= ``umbralResenas`` reseñas.
    - ``dev_pct_pos_previo``: promedio simple de la recepción positiva de esos juegos
      elegibles únicos, sin contar dos veces colaboraciones; NaN si no hay.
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

    # Cada desarrollador aporta: (a) su historial individual para el máximo y
    # (b) parejas (juego actual, antecedente elegible). Estas últimas se deduplican
    # por (app_id actual, app_id anterior) antes de contar y promediar.
    # Así una colaboración entre desarrolladores no da doble peso al mismo juego.
    repetidos = entidades[entidades.groupby("desarrollador")["app_id"].transform("size") > 1]
    previos_individuales = []
    parejas_elegibles = []
    for _, grupo in repetidos.groupby("desarrollador", sort=False):
        fechas = grupo["fecha"].to_numpy(dtype="datetime64[ns]")
        limites = grupo["fecha_limite"].to_numpy(dtype="datetime64[ns]")
        apps = grupo["app_id"].to_numpy()
        anterior = np.searchsorted(fechas, fechas, side="left")
        previos_individuales.append(pd.DataFrame({
            "app_id": apps, "n_prev": anterior,
        }))

        # Posiciones de los lanzamientos que sí tienen reseñas suficientes.
        pos_elegibles = np.flatnonzero(grupo["elegible"].to_numpy(dtype=bool))
        if not len(pos_elegibles):
            continue
        fechas_elegibles = fechas[pos_elegibles]
        # 'left' para 0 meses impide incluir un juego del mismo día.
        lado = "right" if mesesMinimos > 0 else "left"
        cantidades = np.searchsorted(fechas_elegibles, limites, side=lado)
        total = int(cantidades.sum())
        if not total:
            continue
        # Crear pares vectorizados evitando un apply por juego o un producto cruzado.
        offsets = np.repeat(np.cumsum(cantidades) - cantidades, cantidades)
        indice_previo = np.arange(total) - offsets
        parejas_elegibles.append(pd.DataFrame({
            "app_id": np.repeat(apps, cantidades),
            "app_id_previo": apps[pos_elegibles][indice_previo],
            "pct_pos_previo": grupo["pct_pos"].to_numpy()[pos_elegibles][indice_previo],
        }))

    if previos_individuales:
        experiencia = (pd.concat(previos_individuales, ignore_index=True)
                      .groupby("app_id", sort=False)["n_prev"].max())
        salida["dev_n_previos"] = experiencia.reindex(salida.index).fillna(0).astype("int64")

    if parejas_elegibles:
        antecedentes = (pd.concat(parejas_elegibles, ignore_index=True)
                        .drop_duplicates(["app_id", "app_id_previo"]))
        resumen = antecedentes.groupby("app_id", sort=False).agg(
            n_cal=("app_id_previo", "size"),
            promedio=("pct_pos_previo", "mean"),
        )
        salida["dev_n_previos_maduros"] = resumen["n_cal"].reindex(salida.index).fillna(0).astype("int64")
        salida["dev_pct_pos_previo"] = resumen["promedio"].reindex(salida.index)
        salida["dev_sin_historial"] = salida["dev_n_previos_maduros"].eq(0)
    return salida


@bloqueVariables("pub_")
def variablesPublisher(df: pd.DataFrame, mesesMinimos: int = config.MESES_ANTIGUEDAD_HISTORIAL,
                       umbralResenas: int = config.UMBRAL_RESENAS) -> pd.DataFrame:
    """Mismas reglas que ``variablesDesarrollador`` para ``publishers`` (prefijo ``pub_``) más:

    - ``pub_es_autopublicado``: algún desarrollador es también publisher (booleano).
    - ``pub_n_publicados_previos``: cantidad de juegos previos DISTINTOS publicados
      por cualquiera de los publishers asociados, sin duplicar títulos compartidos.
    - ``pub_n_previos_maduros`` y ``pub_pct_pos_previo``: al considerar varios
      publishers, cada app_id elegible se cuenta una sola vez.
      A diferencia de ``pub_n_previos`` (máximo individual), este es el tamaño
      de la unión histórica de publicaciones.
    Control del efecto "fama" (D-009). Issue: S1-08.
    """
    # Copia de trabajo: el bloque no modifica el DataFrame recibido.
    columnas = ["app_id", "publishers", "release_date", "positive", "negative"]
    if "developers" not in df.columns:
        raise ValueError("variablesPublisher: falta columna developers")
    faltantes = [c for c in columnas if c not in df.columns]
    if faltantes:
        raise ValueError(f"variablesPublisher: faltan columnas {faltantes}")

    base = df[columnas].copy()
    base["fecha"] = pd.to_datetime(base["release_date"], errors="coerce")
    positivos = pd.to_numeric(base["positive"], errors="coerce")
    negativos = pd.to_numeric(base["negative"], errors="coerce")
    base["n_resenas"] = positivos + negativos
    base["pct_pos"] = (positivos / base["n_resenas"]).where(base["n_resenas"] > 0)

    # Interpretar listas mediante el parser oficial (nunca split manual).
    # explode crea una fila por pareja (app_id, publisher).
    base["publisher"] = base["publishers"].map(aLista)
    entidades = (base[["app_id", "fecha", "n_resenas", "pct_pos", "publisher"]]
                 .explode("publisher")
                 .dropna(subset=["publisher", "fecha"])
                 .drop_duplicates(["app_id", "publisher"])
                 .sort_values(["publisher", "fecha", "app_id"], kind="stable"))

    salida = pd.DataFrame(index=pd.Index(df["app_id"].to_numpy(), name="app_id"))
    salida["pub_n_previos"] = 0
    salida["pub_n_previos_maduros"] = 0
    salida["pub_pct_pos_previo"] = np.nan
    salida["pub_sin_historial"] = True
    salida["pub_es_autopublicado"] = False
    salida["pub_n_publicados_previos"] = 0
    # Identificar autopublicación por coincidencia entre los nombres registrados.
    # Comparación normalizada únicamente para este indicador (sin codificar nombres).
    devs = df["developers"].map(aLista)
    pubs = df["publishers"].map(aLista)
    salida["pub_es_autopublicado"] = [
        bool({x.casefold().strip() for x in ds} & {x.casefold().strip() for x in ps})
        for ds, ps in zip(devs, pubs)
    ]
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
    repetidos = entidades[entidades.groupby("publisher")["app_id"].transform("size") > 1]
    parciales = []
    for _, grupo in repetidos.groupby("publisher", sort=False):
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
        salida["pub_n_previos"] = historial["n_prev"].reindex(salida.index).fillna(0).astype("int64")
        salida["pub_n_previos_maduros"] = historial["n_cal"].reindex(salida.index).fillna(0).astype("int64")
        salida["pub_pct_pos_previo"] = ((historial["suma"] / historial["n_cal"])
                                       .where(historial["n_cal"] > 0).reindex(salida.index))
        salida["pub_sin_historial"] = salida["pub_n_previos_maduros"].eq(0)
    # Para un solo publisher la unión coincide con su conteo individual.
    salida["pub_n_publicados_previos"] = salida["pub_n_previos"].copy()

    # Con varios publishers, un mismo app_id anterior puede aparecer en varias
    # asociaciones. Se reúne la unión de videojuegos y se deduplica por app_id
    # tanto en el conteo general como en los maduros y en su recepción promedio.
    # Se procesan solo los juegos multipublisher para evitar un cruce global.
    n_por_juego = entidades.groupby("app_id", sort=False)["publisher"].size()
    ids_multipublisher = n_por_juego[n_por_juego > 1].index
    if len(ids_multipublisher):
        historiales = {
            publisher: (
                grupo["fecha"].to_numpy(dtype="datetime64[ns]"),
                grupo["app_id"].to_numpy(),
                grupo["elegible"].to_numpy(dtype=bool),
                grupo["pct_pos"].to_numpy(dtype=float),
            )
            for publisher, grupo in entidades.groupby("publisher", sort=False)
        }
        multiples = entidades[entidades["app_id"].isin(ids_multipublisher)]
        for app_id, grupo in multiples.groupby("app_id", sort=False):
            fecha = grupo["fecha"].iloc[0]
            fecha_actual = fecha.to_datetime64()
            limite = (fecha - pd.DateOffset(months=mesesMinimos)).to_datetime64()
            antecedentes = []
            maduros = []
            for publisher in grupo["publisher"]:
                fechas, ids, elegibles, porcentajes = historiales[publisher]
                # side='left' excluye siempre lanzamientos del mismo día.
                n_anteriores = np.searchsorted(fechas, fecha_actual, side="left")
                if n_anteriores:
                    antecedentes.append(ids[:n_anteriores])
                lado = "right" if mesesMinimos > 0 else "left"
                n_maduros = np.searchsorted(fechas, limite, side=lado)
                if n_maduros:
                    validos = elegibles[:n_maduros]
                    if np.any(validos):
                        maduros.append(pd.DataFrame({
                            "app_id": ids[:n_maduros][validos],
                            "pct_pos": porcentajes[:n_maduros][validos],
                        }))
            salida.at[app_id, "pub_n_publicados_previos"] = (
                np.unique(np.concatenate(antecedentes)).size if antecedentes else 0
            )
            if maduros:
                # La recepción de un videojuego previo es única y no debe
                # ponderarse más por aparecer ligado a varios publishers.
                juegos_unicos = (pd.concat(maduros, ignore_index=True)
                                 .drop_duplicates(subset="app_id"))
                salida.at[app_id, "pub_n_previos_maduros"] = len(juegos_unicos)
                salida.at[app_id, "pub_pct_pos_previo"] = juegos_unicos["pct_pos"].mean()
                salida.at[app_id, "pub_sin_historial"] = False
            else:
                salida.at[app_id, "pub_n_previos_maduros"] = 0
                salida.at[app_id, "pub_pct_pos_previo"] = np.nan
                salida.at[app_id, "pub_sin_historial"] = True
    return salida
