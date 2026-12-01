# Notebooks

Ejecutar en orden numérico. Cada notebook exporta sus figuras a `reports/figures/` y sus métricas a `reports/metrics/`.

- Los notebooks numerados se versionan **con** resultados para que las gráficas se vean en GitHub.
- Los de `borradores/` se versionan sin resultados (`nbstripout`).

## Datos

Todos los notebooks (`02_eda` y `02a` a `02d`) leen la versión congelada del 2026-11-24 con `cargarSlim()` desde `data/raw/` y la comprueban con `verificarVersion()` (A-008, A-012).

## Análisis exploratorio

Documento: [`docs/03-analisis-exploratorio.md`](../docs/03-analisis-exploratorio.md).

| Notebook | Contenido | Origen |
|---|---|---|
| `02_eda.ipynb` | Resumen del conjunto, ceros «sin dato», lanzamientos por año y variable objetivo | Nuevo |
| `02a_antiguedad_resenas.ipynb` | Antigüedad vs volumen de reseñas | Script `antiguedadVsResenas.py` (eliminado) |
| `02b_percentiles_cohorte.ipynb` | Percentiles dentro de la cohorte de lanzamiento | Script `percentilesPorCohorte.py` (eliminado) |
| `02c_resenas_genero_categoria.ipynb` | Mediana de reseñas por género y categoría | Script `medianaResenasPorGenero.py` (eliminado) |
| `02d_evolucion_top100.ipynb` | Evolución mensual del top 100 por recomendaciones | Script `evolucion_top100_recomendaciones.py` (eliminado) |

`02d` calcula el ranking con la versión congelada y lo guarda en `data/interim/top100.csv`. El historial mensual se reutiliza de `data/interim/hist.csv` (descargado de Steam el 2026-11-22) y solo se descargan los juegos que falten. Cambia `descargarHistorial = True` para volver a consultar Steam para los 100 juegos; los datos cambiarán.
