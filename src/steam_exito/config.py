"""Parámetros únicos del proyecto. Todo valor que sea una decisión del equipo vive aquí.

Regla: ninguna función hardcodea umbrales, años ni listas de columnas; los lee de este módulo.
Cambiar una decisión (p. ej. el umbral de reseñas) = cambiar una línea aquí.
"""
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT_DIR / "data"
REPORTS_DIR = ROOT_DIR / "reports"

SEMILLA = 42

# Versión congelada de los datos (acuerdo A-005)
VERSION_DATOS = {
    "fuente": "Kaggle: hubertsidorowicz/steam-games-dataset-daily-updates (steam_games.csv)",
    "fecha_descarga": "2026-11-24",
    "fecha_max_lanzamiento": "2026-11-24",
    "filas": 151023,
    "columnas": 33,
    "sha256_parquet_original": "eb64467236ae174808e76ff94e8f9304bcc0ad7faec756c2bc9099cb49431992",
    "huella_app_id": "337e875fa555995e2668a38019fe3c5bb4567418c2e92dd09c166d0a9c9d0cd3",   # no depende de cómo se partió el archivo
}

# Decisiones de muestra y objetivo (ver docs/decisiones/ y docs/equipo/acuerdos.md)
UMBRAL_RESENAS = 50                    # decisión 0002 aceptada (D-014, D-034)
UMBRALES_SENSIBILIDAD = (30, 50, 100)  # A-003
ANIO_MAX = 2024                        # D-002, D-033: se excluyen 2025 y 2026 (decisión 0004)
ANIO_MIN = None                        # sin año de inicio: todo el historial (D-033, decisión 0004)
ANIO_MIN_SENSIBILIDAD = 2019           # D-033: el corte desde 2019 es solo análisis de sensibilidad
MESES_ANTIGUEDAD_HISTORIAL = 12        # solo juegos previos con >= N meses cuentan en el historial
OBJETIVO_PRINCIPAL = "y_pct_pos"       # D-003
PESOS_DE_MUESTRA = None                # D-008: sin pesos por ahora
PRECIO_MAX_VALIDO = 100_000            # D-004: los registros de 107,500 USD se eliminan
CORTES_PRECIO = [0, 5, 10, 20, 40]     # S1-02: límites superiores (USD) de precio_rango 0..4; >40 es el rango 5 (EDA §5.1)

FRACCION_TRAIN = 0.70                  # partición temporal por cuantiles de fecha
FRACCION_VALID = 0.15

Z_WILSON = 1.96             # intervalo de Wilson al 95 %
CUANTIL_BUENO = 0.75        # y_bueno = cuartil superior de la cohorte
COHORTE_MIN_JUEGOS = 200    # años con menos juegos se agrupan en "<= año" (EDA 02b)

# Disponibilidad temporal de las columnas (docs/02-diccionario-datos.md)
COLUMNAS_POST = [
    "positive", "negative", "estimated_owners", "recommendations", "peak_ccu",
    "metacritic_score", "user_score", "average_playtime_forever",
    "median_playtime_forever", "average_playtime_2weeks", "median_playtime_2weeks",
    "tags", "metacritic_url",
]
# Pre*: se conoce antes, pero el valor guardado es el actual de la tienda (D-010, ampliada por D-027)
VARIABLES_PRE_ASTERISCO = [
    "price", "dlc_count", "packages", "screenshots", "movies", "tags",
    "supported_languages", "full_audio_languages", "categories",
    "achievements", "has_website", "has_support_email",   # D-027: derivan por año (auditoría S1-09)
]
# Pre* a nivel de modelo (D-027): columnas predictoras que se quitan en el escenario sin Pre* (S2-05)
PRE_ASTERISCO_PREFIJOS = ("precio_", "cat_", "idi_")
PRE_ASTERISCO_COLUMNAS = ("ficha_logros_log", "ficha_tiene_logros", "ficha_tiene_sitio", "ficha_tiene_correo_soporte")
# windows: casi constante; no es predictora individual, solo cuenta en ficha_n_plataformas (D-036)
COLUMNAS_DESCARTAR = [
    "dlc_count", "steam_spy_available", "windows", "tags", "packages",
    "header_image", "detailed_description", "metacritic_url",
]
COLUMNAS_CERO_ES_NULO = [
    "recommendations", "peak_ccu", "metacritic_score", "user_score",
    "average_playtime_forever", "median_playtime_forever",
    "average_playtime_2weeks", "median_playtime_2weeks",
]
# Columnas de lista donde "[]" = sin dato (en full_audio_languages [] es un valor real)
COLUMNAS_LISTA = ["developers", "publishers", "genres", "categories", "supported_languages"]

# Géneros (D-005)
GENEROS_JUEGO = ["Action", "Adventure", "Casual", "Simulation", "Strategy", "RPG", "Sports", "Racing", "Massively Multiplayer"]
ETIQUETAS_MARKETING = ["Indie", "Early Access", "Free To Play"]
AVISO_CONTENIDO = ["Violent", "Gore", "Nudity", "Sexual Content"]
GENEROS_NO_JUEGO = [
    "Utilities", "Design & Illustration", "Animation & Modeling", "Education",
    "Video Production", "Game Development", "Audio Production", "Software Training",
    "Photo Editing", "Web Publishing", "Accounting", "Movie", "Documentary",
    "Episodic", "Short", "Tutorial", "360 Video",
]
GENEROS_NO_JUEGO_SOLO_SI_UNICOS = ["Education", "Episodic", "Short"]
MAPA_GENEROS_TRADUCIDOS = {
    "Aventure": "Adventure", "Occasionnel": "Casual", "インディー": "Indie",
    "早期アクセス": "Early Access", "Strategie": "Strategy", "Gratuit": "Free To Play",
    "Indépendant": "Indie", "Stratégie": "Strategy", "Aventura": "Adventure",
    "Simuladores": "Simulation",
}
CATEGORIAS_EXCLUIR = ["Steam Trading Cards"]   # Steam la activa según las ventas

# Convenciones del pipeline
COLUMNAS_BASE = ["app_id", "name", "release_date"]
PREFIJOS = {
    "precio": "precio_", "fecha": "fecha_", "ficha": "ficha_",
    "generos": "gen_", "categorias": "cat_", "idiomas": "idi_",
    "desarrollador": "dev_", "publisher": "pub_", "objetivo": "y_",
}


# ===================== Sprint 2 (parche S2-00, Anexo A de docs/equipo/sprint-2-tareas.md) =====================
# PRE_ASTERISCO_PREFIJOS y PRE_ASTERISCO_COLUMNAS (D-027) están arriba, junto a VARIABLES_PRE_ASTERISCO.
# Predictores y grupos (ablación). Se selecciona SIEMPRE por prefijo; nunca por nombre de columna suelto.
PREDICTORES_PREFIJOS = ("precio_", "fecha_", "ficha_", "gen_", "cat_", "idi_", "dev_", "pub_")
GRUPOS_VARIABLES = {
    "precio": ("precio_",), "fecha": ("fecha_",), "ficha": ("ficha_",), "generos": ("gen_",),
    "categorias": ("cat_",), "idiomas": ("idi_",), "desarrollador": ("dev_",), "publisher": ("pub_",),
}

OBJETIVO_CLASIFICACION = "y_bueno"
NOMBRE_TABLA_MODELO = "steam_modelo"
NOMBRE_PARTICION = "particion"
NOMBRE_GRUPOS_DEV = "grupos_desarrollador"

# Validación y remuestreo
CV_TEMPORAL_SPLITS = 5            # validación hacia adelante dentro de train
N_ITER_BUSQUEDA = 40              # búsqueda aleatoria (regresión)
N_ITER_BUSQUEDA_CLASIF = 20
N_BOOTSTRAP = 1000                # contraste final (S2-07)
N_BOOTSTRAP_ABLACION = 200        # errores estándar de la ablación (S2-05, S2-06)
N_REPETICIONES_PERMUTACION = 10   # S2-08
MIN_JUEGOS_SUBGRUPO = 100         # análisis de errores por subgrupo (S2-07)
MESES_SENSIBILIDAD_HISTORIAL = 24 # S2-06: sensibilidad de la madurez del historial

# Evaluación final en prueba (S2-07, Alejandra, #53)
B1_PRUEBA_ESPERADO = {"rmse": 0.150, "sesgo": 0.067}  # decisión 0003: media de train en prueba
TOLERANCIA_B1 = 0.002          # diferencia máxima aceptada en el chequeo de B1
NIVEL_CONFIANZA = 0.95         # IC del contraste de H0 (S2-07)
N_BINS_CALIBRACION = 10        # deciles de la gráfica de calibración (S2-07)

# Rejillas para elegir la regularización (S2-02)
ALPHAS_RIDGE = (0.001, 0.01, 0.1, 1, 10, 100, 1000, 10000, 100000)  # S2-02: hasta 1e5 para que el óptimo no quede en el borde
ALPHAS_LASSO = (0.0001, 0.0003, 0.001, 0.003, 0.01, 0.03, 0.1)
L1_RATIOS = (0.1, 0.3, 0.5, 0.7, 0.9)
CS_LOGISTICA = (0.001, 0.01, 0.1, 1, 10, 100)  # C = 1/lambda de la logística L2; incluye el valor base 1.0
SCORING_LOGISTICA = "roc_auc"                  # criterio de la CV temporal para elegir C (AUC, D-028)

# Parámetros base ("sin ajustar"): S2-02, S2-03, S2-09
PARAMS_BASE = {
    "ridge": {"alpha": 1.0},
    "lasso": {"alpha": 0.001, "max_iter": 10000},
    "elasticnet": {"alpha": 0.001, "l1_ratio": 0.5, "max_iter": 10000},  # max_iter: convergencia con alpha pequeño
    "logistica": {"C": 1.0, "max_iter": 1000},
    "rf": {"n_estimators": 300, "min_samples_leaf": 5, "max_features": 0.5, "n_jobs": -1},
    "hgb": {"learning_rate": 0.05, "max_iter": 300, "max_leaf_nodes": 31,
            "min_samples_leaf": 50, "l2_regularization": 1.0, "early_stopping": False},
}
# Espacios de búsqueda (S2-04). Lista = categórico; ("log", a, b) = log-uniforme; ("int", a, b) = entero uniforme.
ESPACIO_BUSQUEDA = {
    "rf": {"n_estimators": [300, 600], "max_depth": [None, 8, 12, 16], "min_samples_leaf": [1, 3, 5, 10, 20],
           "max_features": [0.2, 0.33, 0.5, 0.8, 1.0]},
    "hgb": {"learning_rate": ("log", 0.02, 0.2), "max_iter": [200, 400, 800], "max_leaf_nodes": [15, 31, 63],
            "min_samples_leaf": [20, 50, 100], "l2_regularization": [0.0, 0.1, 1.0, 10.0]},
}

# Curva de validación de S2-04 (07_curva_validacion.png): hiperparámetro principal y valores por modelo
CURVA_VALIDACION = {
    "hgb": ("max_iter", (50, 100, 200, 300, 400, 800, 1600)),   # 300 = PARAMS_BASE["hgb"]
    "rf": ("min_samples_leaf", (1, 3, 5, 10, 20, 50)),          # 5 = PARAMS_BASE["rf"]
}

# Regla de selección de s2_comparar.py (S2-04): candidatos y orden de simplicidad (menor = más simple)
MODELOS_CANDIDATOS = ("B3_OLS", "ridge", "lasso", "elasticnet", "rf", "hgb")
ORDEN_SIMPLICIDAD = {"B3_OLS": 0, "ridge": 1, "lasso": 2, "elasticnet": 2, "rf": 3, "hgb": 4}
# Nombres que usan los CSV de resultados -> nombre canónico de arriba (06c de S2-03)
ALIAS_MODELOS = {"RandomForest": "rf", "HistGradientBoosting": "hgb"}

# --- Se llenan al congelar (NO editar a mano fuera de los PR indicados) ---
# "params" sustituye a PARAMS_BASE[modelo]; {} = parámetros base.
# S2-04 (#50), 2026-12-07 -> etiqueta candidato-v1: HGB gana la regla de selección; la búsqueda
# (07_bitacora_busqueda.csv) no mejora la validación por más de 1 EE, así que quedan los base (07_candidato.csv).
PARAMS_CANDIDATO = {"modelo": "hgb", "params": {}}
# S2-09 (#80, Alejandra): HGB con parámetros base; umbral que maximiza F1 en validación (D-028, 06d_params_clasificador.json).
PARAMS_CLASIFICADOR = {"modelo": "hgb", "params": {}, "umbral": 0.25498891091928716}
# D-026 (#86), 2026-12-09: ablación de S2-05 (#89) y S2-06 (#90), bootstrap por desarrollador;
# se van fecha y ficha (ΔRMSE <= 1 EE). Detalle en reports/metrics/07_grupos_finales.csv.
GRUPOS_FINALES = ('precio', 'generos', 'categorias', 'idiomas', 'desarrollador', 'publisher')

# S2-08 (#54, Luis), 2026-12-10: parámetros de la interpretación (permutación,
# dependencia parcial y contraste de H1 a H6). Los lee scripts/s2_08_interpretacion.py.
INTERPRETACION = {
    "precio_anclas_usd": {"precio_gratis": 0, "precio_bajo": 5,
                          "precio_medio_1": 10, "precio_medio_2": 20, "precio_alto": 40},
    "idiomas_anclas": {"idiomas_bajo": 1, "idiomas_medio": 6, "idiomas_alto": 11},
    "historial_cuantiles": (0.25, 0.75),
    "pdp_cuantiles": (0.05, 0.95),
    "pdp_puntos": 25,
    "min_soporte_ancla": 10,
    "precio_vecindad_usd": 1.0,
    "contrastes_binarios": {
        "casual": "gen_Casual", "mmo": "gen_Massively_Multiplayer",
        "early_access": "gen_mkt_EarlyAccess", "logros": "cat_steam_achievements",
        "cloud": "cat_steam_cloud", "control": "cat_full_controller_support",
    },
    "columnas_plataforma": ("ficha_mac", "ficha_linux", "ficha_n_plataformas"),
    "pred_atol": 1e-9,
    "pred_rtol": 1e-9,
    "top_figura": 20,
    "simulacro_n": 600,
}

