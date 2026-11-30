"""Variables de la ficha de la tienda: plataformas, logros, sitio y soporte. Responsable: Filiberto.

Issue: S1-03. Son Pre/Pre*: se leen de la tienda actual (D-010).

Es un bloque de variables (decorador ``bloqueVariables``): recibe el DataFrame limpio, con
``mac``, ``linux`` y ``windows`` como booleanos anulables y ``achievements`` como entero anulable
(S1-01), y devuelve un DataFrame indexado por ``app_id`` con una fila por juego de la entrada.
"""
import numpy as np
import pandas as pd

from steam_exito.contrato import bloqueVariables

# Indicadores has_* que crea carga._aIndicadores, y la columna ficha_* que produce cada uno
INDICADORES_FICHA = {
    "has_website": "ficha_tiene_sitio",
    "has_support_url": "ficha_tiene_soporte_url",
    "has_support_email": "ficha_tiene_correo_soporte",
    "has_notes": "ficha_aviso_adulto",
}


def _aBool(serie: pd.Series) -> pd.Series:
    """Booleano sin nulos: <NA> -> False."""
    return serie.astype("boolean").fillna(False).astype(bool)


@bloqueVariables("ficha_")
def variablesFicha(df: pd.DataFrame) -> pd.DataFrame:
    """Espera ``mac``, ``linux`` y ``windows`` como booleanos anulables, es decir, después de
    ``limpieza_basica.convertirTipos`` (S1-01).

    Columnas esperadas (índice app_id):

    - ``ficha_mac``, ``ficha_linux`` (booleanos; NaN -> False) y ``ficha_n_plataformas`` (0 a 3,
      contando Windows). ``windows`` casi no varía y no se devuelve por separado.
    - ``ficha_logros_log``: log1p(achievements) y ``ficha_tiene_logros``.
    - ``ficha_tiene_sitio``, ``ficha_tiene_soporte_url``, ``ficha_tiene_correo_soporte``,
      ``ficha_aviso_adulto`` (a partir de los indicadores ``has_*`` del parquet).
    NO incluir ``dlc_count`` (D-010: sigue al éxito) ni ``metacritic_score`` (POST).

    Reglas de negocio:
    - ``ficha_n_plataformas`` suma Windows, Mac y Linux con los nulos como False. Puede valer 0 en
      los pocos juegos que no marcan ninguna plataforma; no se recorta para no ocultar el dato.
    - ``achievements`` nulo se trata como «sin logros» (0), igual que en el EDA §5
      (``achievements.fillna(0) > 0``). Con los datos congelados, los nulos se comportan como los
      ceros: solo el 0.6 % de los 26,937 juegos con nulo y de los 43,540 con 0 tiene la categoría
      «Steam Achievements», contra el 88.7 % de los juegos con logros. Por robustez, un valor
      negativo se recorta a 0 antes de ``log1p``.
    - Los indicadores ``has_*`` nulos se tratan como False (no hay sitio, soporte o aviso).
    """
    mac = _aBool(df["mac"])
    linux = _aBool(df["linux"])
    windows = _aBool(df["windows"])
    logros = pd.to_numeric(df["achievements"], errors="coerce").fillna(0).astype(float)
    logros = logros.clip(lower=0)
    salida = pd.DataFrame({
        "ficha_mac": mac,
        "ficha_linux": linux,
        "ficha_n_plataformas": (windows.astype(int) + mac.astype(int) + linux.astype(int)),
        "ficha_logros_log": np.log1p(logros),
        "ficha_tiene_logros": logros > 0,
    })
    for origen, destino in INDICADORES_FICHA.items():
        salida[destino] = _aBool(df[origen])
    salida.index = pd.Index(df["app_id"].to_numpy(), name="app_id")
    return salida
