"""Generación de datos sintéticos para las pruebas de modelado.

Responsable: Luis.
Issue: S2-01.
"""

import numpy as np
import pandas as pd

from steam_exito import config
from steam_exito.evaluacion import particionTemporal


def tablaSintetica(n=400, semilla=config.SEMILLA):
    """Genera videojuegos sintéticos con el esquema de modelado.

    Recibe el número de observaciones y una semilla aleatoria.
    Devuelve una tabla y una partición temporal indexada por app_id.
    No utiliza datos reales ni escribe archivos.
    """

    if n <= 0:
        raise ValueError("El número de observaciones debe ser positivo")

    # inicializar el generador aleatorio
    rng = np.random.default_rng(semilla)

    # generar identificadores y fechas
    fechas = pd.date_range(
        start="2015-01-01",
        end=f"{config.ANIO_MAX}-12-31",
        periods=n
    ).normalize()

    tabla = pd.DataFrame({
        "app_id": np.arange(1, n + 1),
        "name": [f"Juego sintético {i}" for i in range(n)],
        "release_date": fechas
    })

    # generar variables de precio
    precio = rng.uniform(0, 60, n)
    precio[rng.random(n) < 0.20] = 0

    tabla["precio_log"] = np.log1p(precio)
    tabla["precio_es_gratis"] = precio == 0
    tabla["precio_sin_dato"] = False

    tabla["precio_rango"] = np.searchsorted(
        config.CORTES_PRECIO,
        precio,
        side="left"
    )

    tabla["precio_pct_cohorte"] = (
        pd.Series(precio)
        .groupby(fechas.year)
        .rank(pct=True)
    )

    # generar variables de calendario
    mes = fechas.month
    diaSemana = fechas.day_of_week

    tabla["fecha_mes"] = mes
    tabla["fecha_dia_semana"] = diaSemana

    tabla["fecha_mes_sin"] = np.sin(
        2 * np.pi * (mes - 1) / 12
    )

    tabla["fecha_mes_cos"] = np.cos(
        2 * np.pi * (mes - 1) / 12
    )

    tabla["fecha_es_fin_de_semana"] = diaSemana >= 5

    # generar características de la ficha
    tabla["ficha_mac"] = rng.random(n) < 0.30
    tabla["ficha_linux"] = rng.random(n) < 0.20

    tabla["ficha_n_plataformas"] = (
        1
        + tabla["ficha_mac"].astype(int)
        + tabla["ficha_linux"].astype(int)
    )

    logros = rng.integers(0, 100, n)

    tabla["ficha_logros_log"] = np.log1p(logros)
    tabla["ficha_tiene_logros"] = logros > 0
    tabla["ficha_tiene_sitio"] = rng.random(n) < 0.60
    tabla["ficha_tiene_soporte_url"] = rng.random(n) < 0.50
    tabla["ficha_tiene_correo_soporte"] = rng.random(n) < 0.70
    tabla["ficha_aviso_adulto"] = rng.random(n) < 0.10

    # generar indicadores de géneros
    columnasGeneros = []

    for genero in config.GENEROS_JUEGO:

        columna = f"gen_{genero.replace(' ', '_')}"

        tabla[columna] = rng.integers(0, 2, n)

        columnasGeneros.append(columna)

    for etiqueta in config.ETIQUETAS_MARKETING:

        columna = "gen_mkt_" + "".join(etiqueta.split())

        tabla[columna] = rng.integers(0, 2, n)

    tabla["gen_aviso_maduro"] = rng.integers(0, 2, n)

    tabla["gen_n_generos"] = (
        tabla[columnasGeneros].sum(axis=1)
    )

    tabla["gen_sin_dato"] = (
        tabla["gen_n_generos"] == 0
    ).astype(int)

    # reproducir las categorías del esquema real
    columnasCategorias = [
        "cat_category_playable_at_your_own_pace",
        "cat_adjustable_difficulty",
        "cat_adjustable_text_size",
        "cat_camera_comfort",
        "cat_captions_available",
        "cat_co_op",
        "cat_color_alternatives",
        "cat_cross_platform_multiplayer",
        "cat_custom_volume_controls",
        "cat_dualsense_controller_support",
        "cat_dualshock_controller_support",
        "cat_family_sharing",
        "cat_full_controller_support",
        "cat_in_app_purchases",
        "cat_includes_level_editor",
        "cat_keyboard_only_option",
        "cat_mmo",
        "cat_mouse_only_option",
        "cat_multi_player",
        "cat_online_co_op",
        "cat_online_pvp",
        "cat_partial_controller_support",
        "cat_playable_without_timed_input",
        "cat_pvp",
        "cat_remote_play_together",
        "cat_remote_play_on_tv",
        "cat_save_anytime",
        "cat_shared_split_screen",
        "cat_shared_split_screen_co_op",
        "cat_shared_split_screen_pvp",
        "cat_single_player",
        "cat_stats",
        "cat_steam_achievements",
        "cat_steam_cloud",
        "cat_steam_leaderboards",
        "cat_steam_workshop",
        "cat_stereo_sound",
        "cat_subtitle_options",
        "cat_surround_sound",
        "cat_touch_only_option",
        "cat_tracked_controller_support",
        "cat_vr_only"
    ]

    categorias = pd.DataFrame(
        rng.binomial(
            1,
            0.20,
            size=(n, len(columnasCategorias))
        ),
        columns=columnasCategorias
    )

    tabla = pd.concat([tabla, categorias], axis=1)

    tabla["cat_n_otras"] = rng.integers(0, 3, n)

    tabla["cat_n_total"] = (
        tabla[columnasCategorias].sum(axis=1)
        + tabla["cat_n_otras"]
    )

    # generar características de idiomas
    tabla["idi_n_idiomas"] = rng.integers(0, 15, n)

    tabla["idi_n_audio"] = np.floor(
        rng.random(n) * (tabla["idi_n_idiomas"] + 1)
    ).astype(int)

    tabla["idi_tiene_ingles"] = rng.integers(0, 2, n)
    tabla["idi_tiene_espanol"] = rng.integers(0, 2, n)
    tabla["idi_tiene_chino"] = rng.integers(0, 2, n)
    tabla["idi_tiene_ruso"] = rng.integers(0, 2, n)

    tabla["idi_sin_dato"] = (
        tabla["idi_n_idiomas"] == 0
    ).astype(int)

    # generar historial del desarrollador
    tabla["dev_n_previos"] = rng.integers(0, 20, n)

    tabla["dev_n_previos_maduros"] = np.floor(
        rng.random(n) * (tabla["dev_n_previos"] + 1)
    ).astype(int)

    tabla["dev_pct_pos_previo"] = rng.uniform(0.40, 0.95, n)

    tabla["dev_sin_historial"] = (
        tabla["dev_n_previos_maduros"] == 0
    )

    # representar desarrolladores sin historial disponible
    tabla.loc[
        tabla["dev_sin_historial"],
        "dev_pct_pos_previo"
    ] = np.nan

    # generar historial del publisher
    tabla["pub_n_previos"] = rng.integers(0, 30, n)

    tabla["pub_n_previos_maduros"] = np.floor(
        rng.random(n) * (tabla["pub_n_previos"] + 1)
    ).astype(int)

    tabla["pub_pct_pos_previo"] = rng.uniform(0.40, 0.95, n)

    tabla["pub_sin_historial"] = (
        tabla["pub_n_previos_maduros"] == 0
    )

    tabla["pub_es_autopublicado"] = rng.random(n) < 0.60

    tabla["pub_n_publicados_previos"] = tabla["pub_n_previos"]

    tabla.loc[
        tabla["pub_sin_historial"],
        "pub_pct_pos_previo"
    ] = np.nan

    # generar el número de reseñas
    tabla["y_n_resenas"] = rng.integers(
        config.UMBRAL_RESENAS,
        1000,
        n
    )

    # introducir una relación conocida entre predictores y objetivo
    historial = tabla["dev_pct_pos_previo"].fillna(0.75)

    objetivo = (
        0.30
        + 0.60 * historial
        + 0.005 * tabla["idi_n_idiomas"]
        + rng.normal(0, 0.08, n)
    )

    probabilidad = np.clip(objetivo, 0, 1)

    positivas = rng.binomial(
        tabla["y_n_resenas"].to_numpy(),
        probabilidad
    )

    tabla["y_pct_pos"] = positivas / tabla["y_n_resenas"]

    # calcular el límite inferior de wilson
    p = tabla["y_pct_pos"]
    resenas = tabla["y_n_resenas"]
    z = config.Z_WILSON

    tabla["y_wilson_inf"] = (
        p + z**2 / (2 * resenas)
        - z * np.sqrt(
            p * (1 - p) / resenas
            + z**2 / (4 * resenas**2)
        )
    ) / (1 + z**2 / resenas)

    # calcular el percentil por año de lanzamiento
    tabla["y_pct_cohorte"] = (
        tabla.groupby(
            tabla["release_date"].dt.year
        )["y_pct_pos"].rank(pct=True)
    )

    # identificar los juegos del cuartil superior
    tabla["y_bueno"] = (
        tabla["y_pct_cohorte"] > config.CUANTIL_BUENO
    ).astype(int)

    # construir la partición temporal
    particion = particionTemporal(tabla)

    return tabla, particion