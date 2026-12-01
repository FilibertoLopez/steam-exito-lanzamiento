"""Genera la tabla y figura de sensibilidad de la muestra (S1-12)."""
from pathlib import Path
import sys

import matplotlib.pyplot as plt
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR / "src"))

from steam_exito import carga, config
from steam_exito.variables_generos import quitarNoJuegos
from steam_exito.limpieza_basica import (
    convertirTipos,
    limpiarFechas,
    limpiarPrecios,
    marcarSinDato,
)
from steam_exito.muestra import construirObjetivo, sensibilidadMuestra


def main():
    df = carga.cargarSlim()
    carga.verificarVersion(df)
    df = convertirTipos(df)
    df = limpiarFechas(df)
    df = limpiarPrecios(df)
    df = marcarSinDato(df)
    df = quitarNoJuegos(df)

    objetivo = construirObjetivo(df)
    df = df.set_index("app_id").join(objetivo).reset_index()
    tabla = sensibilidadMuestra(df)

    carpetaMetricas = config.REPORTS_DIR / "metrics"
    carpetaFiguras = config.REPORTS_DIR / "figures"
    carpetaMetricas.mkdir(parents=True, exist_ok=True)
    carpetaFiguras.mkdir(parents=True, exist_ok=True)

    rutaCsv = carpetaMetricas / "03_sensibilidad_muestra.csv"
    rutaFigura = carpetaFiguras / "03_sensibilidad_muestra.png"
    tabla.to_csv(rutaCsv, index=False, encoding="utf-8", float_format="%.6f")

    etiquetasAnio = tabla["anio_min"].drop_duplicates().tolist()
    colores = plt.get_cmap("tab10").colors
    figura, ejes = plt.subplots(1, 2, figsize=(12, 5))

    for indice, anioMin in enumerate(etiquetasAnio):
        grupo = tabla[tabla["anio_min"] == anioMin]
        etiqueta = "Todo el historial" if anioMin == "todo" else f"Desde {anioMin}"
        color = colores[indice]
        ejes[0].plot(
            grupo["umbral"],
            grupo["n_juegos"],
            marker="o",
            label=etiqueta,
            color=color,
        )
        ejes[1].plot(
            grupo["umbral"],
            grupo["pct_pos_desv"],
            marker="o",
            label=etiqueta,
            color=color,
        )

    ejes[0].set_title("Tamaño de la muestra")
    ejes[0].set_xlabel("Umbral mínimo de reseñas")
    ejes[0].set_ylabel("Número de juegos")
    ejes[1].set_title("Dispersión de la proporción positiva")
    ejes[1].set_xlabel("Umbral mínimo de reseñas")
    ejes[1].set_ylabel("Desviación muestral de y_pct_pos")
    for eje in ejes:
        eje.set_xticks(sorted(tabla["umbral"].unique()))
        eje.grid(True, alpha=0.3)
        eje.legend(title="Año mínimo")

    figura.suptitle("Sensibilidad de la muestra al umbral y al periodo")
    figura.tight_layout()
    figura.savefig(rutaFigura, dpi=160, bbox_inches="tight")
    plt.close(figura)

    print(tabla.to_string(index=False))
    print(f"CSV: {rutaCsv}")
    print(f"Figura: {rutaFigura}")


if __name__ == "__main__":
    main()
