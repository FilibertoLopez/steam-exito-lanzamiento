"""Genera las figuras y tablas de apoyo de la sección 7 del reporte (S1-R4).

Uso (desde la raíz del repositorio, con el entorno activado):
    python scripts/generar_figuras_reporte.py              # todo, con los datos congelados
    python scripts/generar_figuras_reporte.py --sin-datos  # solo la Figura 7.1 (no usa datos)

Salidas (reports/figures y reports/metrics):
    03_reporte_fig7_1_pipeline.png      Figura 7.1  Flujo del procesamiento
    03_reporte_fig7_2_embudo.png        Figura 7.2  Embudo de filas
    03_reporte_fig7_3_objetivo.png      Figura 7.3  Distribución de y_pct_pos en la muestra
    03_reporte_fig7_5_particion.png     Figura 7.5  Partición temporal
    03_reporte_embudo.csv               Tabla 7.1   Embudo de filas
    03_reporte_particion_media.csv      Tabla 7.4   Partición con media de y_pct_pos

La Figura 7.4 (sensibilidad) la genera el script de S1-12; aquí no se repite.
Si quitarNoJuegos (S1-04) todavía no está implementada, el embudo y la muestra se calculan sin ese paso
y el script lo avisa: vuelve a correrlo cuando S1-04 esté en la rama.
"""
from pathlib import Path
import argparse
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.patches import FancyBboxPatch
import numpy as np
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR / "src"))

try:  # colores y estilo del proyecto; si no están disponibles se usan valores propios
    from steam_exito.graficas import COLOR, COLOR_2, estiloBase
except Exception:  # pragma: no cover
    COLOR, COLOR_2 = "#1f77b4", "#d95f02"

    def estiloBase():
        plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False})

COLOR_TEST = "#6a994e"
NOMBRES_CONJUNTO = {"train": "Entrenamiento", "valid": "Validación", "test": "Prueba"}
COLORES_CONJUNTO = {"train": COLOR, "valid": COLOR_2, "test": COLOR_TEST}


def _guardar(fig, ruta: Path) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(ruta, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"Figura: {ruta}")


# --------------------------------------------------------------------------------------------
# Figura 7.1: diagrama del flujo (no usa datos)
# --------------------------------------------------------------------------------------------
def figuraPipeline(ruta: Path) -> None:
    etapas = [
        ("Datos congelados\n24-nov-2026\n151,023 juegos", "#e9ecef"),
        ("Limpieza\ntipos, fechas, precios,\nsin dato y no-juegos", "#dbe9f6"),
        ("Bloques de variables\nprecio_  fecha_  ficha_  gen_\ncat_  idi_  dev_  pub_  y_", "#dbe9f6"),
        ("Ensamblado\nunión por app_id", "#dbe9f6"),
        ("Muestra\n≥ 50 reseñas\ny hasta 2024", "#fde5d0"),
        ("Partición temporal\n70 / 15 / 15\npor fecha", "#fde5d0"),
        ("Tabla de modelado\ndata/processed", "#e9ecef"),
    ]
    fig, ax = plt.subplots(figsize=(11, 3.6))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 3.6)
    ax.axis("off")
    ancho, alto = 2.2, 1.3
    ySup, yInf = 2.0, 0.3
    xs = np.linspace(0.15, 11 - ancho - 0.15, 4)
    posiciones = [(xs[0], ySup), (xs[1], ySup), (xs[2], ySup), (xs[3], ySup),
                  (xs[3], yInf), (xs[2], yInf), (xs[1], yInf)]
    for (texto, color), (x, y) in zip(etapas, posiciones):
        ax.add_patch(FancyBboxPatch((x, y), ancho, alto, boxstyle="round,pad=0.03",
                                    linewidth=1.1, edgecolor="#495057", facecolor=color))
        ax.text(x + ancho / 2, y + alto / 2, texto, ha="center", va="center", fontsize=8.5)
    flecha = dict(arrowstyle="-|>", color="#495057", lw=1.2)
    for i in range(3):  # fila superior, de izquierda a derecha
        ax.annotate("", xy=(posiciones[i + 1][0] - 0.03, ySup + alto / 2),
                    xytext=(posiciones[i][0] + ancho + 0.03, ySup + alto / 2), arrowprops=flecha)
    ax.annotate("", xy=(posiciones[3][0] + ancho / 2, yInf + alto + 0.03),
                xytext=(posiciones[3][0] + ancho / 2, ySup - 0.03), arrowprops=flecha)
    for i in (4, 5):  # fila inferior, de derecha a izquierda
        ax.annotate("", xy=(posiciones[i + 1][0] + ancho + 0.03, yInf + alto / 2),
                    xytext=(posiciones[i][0] - 0.03, yInf + alto / 2), arrowprops=flecha)
    ax.set_title("Figura 7.1. Flujo de preparación de los datos (pipeline)", fontsize=10)
    _guardar(fig, ruta)


# --------------------------------------------------------------------------------------------
# Figura 7.2 y Tabla 7.1: embudo de filas
# --------------------------------------------------------------------------------------------
def tablaEmbudo(pasos: list) -> pd.DataFrame:
    """pasos: lista de (nombre, filas_que_quedan). Devuelve el embudo con las filas quitadas."""
    filas, anterior = [], None
    for nombre, quedan in pasos:
        quitadas = np.nan if anterior is None else anterior - quedan
        filas.append({"paso": nombre, "quitadas": quitadas, "quedan": quedan})
        anterior = quedan
    return pd.DataFrame(filas)


def figuraEmbudo(embudo: pd.DataFrame, ruta: Path) -> None:
    fig, ax = plt.subplots(figsize=(9, 0.62 * len(embudo) + 1.4))
    y = np.arange(len(embudo))[::-1]
    colores = [COLOR_2 if i == len(embudo) - 1 else COLOR for i in range(len(embudo))]
    ax.barh(y, embudo["quedan"], color=colores, alpha=0.85)
    maximo = embudo["quedan"].max()
    for yi, (_, fila) in zip(y, embudo.iterrows()):
        texto = f"{int(fila['quedan']):,}"
        if pd.notna(fila["quitadas"]) and fila["quitadas"] > 0:
            texto += f"   (−{int(fila['quitadas']):,})"
        ax.text(fila["quedan"] + maximo * 0.01, yi, texto, va="center", fontsize=8)
    ax.set_yticks(y)
    ax.set_yticklabels(embudo["paso"], fontsize=8)
    ax.set_xlim(0, maximo * 1.25)
    ax.set_xlabel("juegos que quedan")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{int(v):,}"))
    ax.set_title("Figura 7.2. Embudo de filas: del archivo congelado a la muestra de modelado", fontsize=10)
    _guardar(fig, ruta)


# --------------------------------------------------------------------------------------------
# Figura 7.3: distribución del objetivo
# --------------------------------------------------------------------------------------------
def figuraObjetivo(pctPos: pd.Series, ruta: Path) -> dict:
    y = pd.to_numeric(pctPos, errors="coerce").dropna()
    resumen = {"n": int(len(y)), "media": float(y.mean()), "mediana": float(y.median()),
               "desv": float(y.std()), "asimetria": float(y.skew()),
               "p5": float(y.quantile(0.05)), "p95": float(y.quantile(0.95))}
    fig, ax = plt.subplots(figsize=(8, 3.8))
    ax.hist(y, bins=40, range=(0, 1), color=COLOR, alpha=0.8)
    ax.axvline(resumen["media"], color=COLOR_2, ls="--", lw=1.4, label=f"media = {resumen['media']:.3f}")
    ax.axvline(resumen["mediana"], color="black", ls=":", lw=1.4, label=f"mediana = {resumen['mediana']:.3f}")
    ax.set(xlabel="proporción de reseñas positivas (y_pct_pos)", ylabel="juegos",
           title="Figura 7.3. Distribución de la variable objetivo en la muestra")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{int(v):,}"))
    ax.legend(title=f"n = {resumen['n']:,}\ndesv. = {resumen['desv']:.3f}; asimetría = {resumen['asimetria']:.2f}",
              fontsize=8, title_fontsize=8, loc="upper left")
    _guardar(fig, ruta)
    return resumen


# --------------------------------------------------------------------------------------------
# Figura 7.5 y Tabla 7.4: partición temporal
# --------------------------------------------------------------------------------------------
def tablaParticionMedia(muestra: pd.DataFrame, particion: pd.Series) -> pd.DataFrame:
    tabla = muestra.set_index("app_id").join(particion)
    tabla["release_date"] = pd.to_datetime(tabla["release_date"])
    filas = []
    for conjunto in ("train", "valid", "test"):
        g = tabla.loc[tabla["conjunto"] == conjunto]
        filas.append({
            "conjunto": conjunto,
            "n_juegos": len(g),
            "fecha_min": g["release_date"].min().date().isoformat() if len(g) else "",
            "fecha_max": g["release_date"].max().date().isoformat() if len(g) else "",
            "media_pct_pos": pd.to_numeric(g["y_pct_pos"], errors="coerce").mean(),
        })
    return pd.DataFrame(filas)


def figuraParticion(muestra: pd.DataFrame, particion: pd.Series, cortes: tuple, ruta: Path) -> None:
    tabla = muestra.set_index("app_id").join(particion)
    tabla["release_date"] = pd.to_datetime(tabla["release_date"])
    tabla["anio"] = tabla["release_date"].dt.year
    tabla["y_pct_pos"] = pd.to_numeric(tabla["y_pct_pos"], errors="coerce")
    conteo = tabla.groupby(["anio", "conjunto"]).size().unstack(fill_value=0)
    media = tabla.groupby("anio")["y_pct_pos"].mean()

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9, 6), sharex=True,
                                   gridspec_kw={"height_ratios": [1.2, 1]})
    base = np.zeros(len(conteo))
    for conjunto in ("train", "valid", "test"):
        if conjunto in conteo.columns:
            ax1.bar(conteo.index, conteo[conjunto], bottom=base, width=1.0, align="edge",
                    color=COLORES_CONJUNTO[conjunto], alpha=0.85, label=NOMBRES_CONJUNTO[conjunto])
            base += conteo[conjunto].to_numpy()
    ax1.set(ylabel="juegos en la muestra",
            title="Figura 7.5. Partición temporal 70 / 15 / 15 por fecha de lanzamiento")
    ax1.legend(fontsize=8, loc="upper left")
    ax2.plot(media.index + 0.5, media.values, marker="o", color="black", lw=1.2)
    ax2.set(xlabel="año de lanzamiento", ylabel="media de y_pct_pos")
    posiciones = [c.year + (c.dayofyear - 1) / 365.25 for c in cortes if pd.notna(c)]
    for ax in (ax1, ax2):
        for x in posiciones:
            ax.axvline(x, color="#495057", ls="--", lw=1)
        ax.xaxis.set_major_locator(mticker.MaxNLocator(integer=True))
    for corte, x in zip([c for c in cortes if pd.notna(c)], posiciones):
        ax1.text(x, ax1.get_ylim()[1] * 0.97, f"corte {corte.date().isoformat()} ", rotation=90,
                 va="top", ha="right", fontsize=7,
                 bbox={"facecolor": "white", "alpha": 0.85, "edgecolor": "none", "pad": 1})
    _guardar(fig, ruta)


# --------------------------------------------------------------------------------------------
# Flujo principal (usa los datos congelados y las funciones del pipeline)
# --------------------------------------------------------------------------------------------
def _quitarNoJuegos():
    """Devuelve quitarNoJuegos si S1-04 ya está en la rama; si no, None."""
    try:
        from steam_exito.variables_generos import quitarNoJuegos
    except Exception:
        return None
    return quitarNoJuegos


def main(sinDatos: bool = False) -> None:
    from steam_exito import config
    estiloBase()
    figuras = config.REPORTS_DIR / "figures"
    metricas = config.REPORTS_DIR / "metrics"
    metricas.mkdir(parents=True, exist_ok=True)

    figuraPipeline(figuras / "03_reporte_fig7_1_pipeline.png")
    if sinDatos:
        return

    from steam_exito import carga
    from steam_exito.evaluacion import fechasDeCorte, particionTemporal
    from steam_exito.limpieza_basica import convertirTipos, limpiarFechas, limpiarPrecios, marcarSinDato
    from steam_exito.muestra import construirObjetivo, filtrarMuestra

    df = carga.cargarSlim()
    carga.verificarVersion(df)
    pasos = [("Archivo congelado (24-nov-2026)", len(df))]

    df = convertirTipos(df)
    df = limpiarFechas(df)
    pasos.append(("Fecha de lanzamiento inválida", len(df)))
    df = limpiarPrecios(df)
    pasos.append(("Precio atípico (107,500 USD)", len(df)))
    df = marcarSinDato(df)

    quitar = _quitarNoJuegos()
    conNoJuegos = False
    if quitar is not None:
        try:
            df = quitar(df)
            pasos.append(("No son videojuegos", len(df)))
            conNoJuegos = True
        except NotImplementedError:
            pass
    if not conNoJuegos:
        print("AVISO: quitarNoJuegos (S1-04) no está implementada; las cifras son PRELIMINARES.")

    fechas = pd.to_datetime(df["release_date"], errors="coerce")
    pasos.append((f"Universo hasta {config.ANIO_MAX}", int((fechas.dt.year <= config.ANIO_MAX).sum())))

    objetivo = construirObjetivo(df)
    df = df.set_index("app_id").join(objetivo).reset_index()
    muestra = filtrarMuestra(df)
    pasos.append((f"Muestra de modelado (≥ {config.UMBRAL_RESENAS} reseñas)", len(muestra)))

    embudo = tablaEmbudo(pasos)
    embudo.to_csv(metricas / "03_reporte_embudo.csv", index=False, encoding="utf-8")
    textoEmbudo = embudo.to_string(index=False).replace("≥", ">=").replace("−", "-")
    print(textoEmbudo)
    figuraEmbudo(embudo, figuras / "03_reporte_fig7_2_embudo.png")

    resumen = figuraObjetivo(muestra["y_pct_pos"], figuras / "03_reporte_fig7_3_objetivo.png")
    print({k: round(v, 3) if isinstance(v, float) else v for k, v in resumen.items()})

    particion = particionTemporal(muestra)
    cortes = fechasDeCorte(muestra)
    tablaPart = tablaParticionMedia(muestra, particion)
    tablaPart.to_csv(metricas / "03_reporte_particion_media.csv", index=False, encoding="utf-8",
                     float_format="%.4f")
    print(tablaPart.to_string(index=False))
    print("Cortes:", [c.date().isoformat() for c in cortes])
    figuraParticion(muestra, particion, cortes, figuras / "03_reporte_fig7_5_particion.png")

    if not conNoJuegos:
        print("RECUERDA: vuelve a correr este script cuando S1-04 esté integrada y actualiza las tablas del reporte.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--sin-datos", action="store_true", help="solo genera la Figura 7.1")
    main(parser.parse_args().sin_datos)
