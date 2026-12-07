# Datos

## Fuente

- **Conjunto:** Steam Games Dataset – All Games (Kaggle), con estimaciones de SteamSpy.
- **Autor:** Hubert Sidorowicz · **Licencia:** MIT
- **URL:** <https://www.kaggle.com/datasets/hubertsidorowicz/steam-games-dataset-daily-updates>
- **Frecuencia de actualización:** diaria. **Por eso el proyecto trabaja con una versión congelada** (acuerdos A-005 y A-008).
- **Columnas:** el significado, el tipo, el momento (Pre, Pre\* o Post) y el tratamiento de cada columna están en el [diccionario de datos](../docs/02-diccionario-datos.md).

## Versión congelada del proyecto

| Atributo | Valor |
|---|---|
| Fecha de descarga | 2026-11-24 |
| Última fecha de lanzamiento en los datos | 2026-11-24 |
| Filas × columnas | 151,023 × 33 (42 originales menos 9 columnas pesadas) |
| SHA-256 del parquet original | `eb64467236ae174808e76ff94e8f9304bcc0ad7faec756c2bc9099cb49431992` |
| Huella de `app_id` (verifica la versión) | `337e875fa555995e2668a38019fe3c5bb4567418c2e92dd09c166d0a9c9d0cd3` |

El archivo "slim" quita `about_the_game`, `detailed_description`, `short_description`, `header_image`,
`screenshots`, `movies`, `packages`, `tags` y `metacritic_url`; y convierte `website`, `support_url`,
`support_email` y `notes` en indicadores `has_*`. Se compartió en 8 partes (`steam_parte_1..8.parquet`).

`carga.verificarVersion()` falla si el archivo no coincide con la versión congelada. **No se debe volver a
descargar el dataset de Kaggle**: cambia todos los días y rompería la reproducibilidad.

## Carpetas

| Carpeta | Contenido | ¿Se versiona? |
|---|---|---|
| `raw/` | Las 8 partes `steam_parte_*.parquet` de la versión congelada (PR #23, A-020) | Sí, con Git LFS |
| `interim/` | Resultados intermedios: `top100.csv` y `hist.csv` del notebook `02d` | No |
| `processed/` | Tabla para modelar (`steam_modelo.parquet`), partición (`particion.parquet`), grupos de desarrollador (`grupos_desarrollador.parquet`) y salidas de notebooks como `percentilesCohorte_juegos.csv` (`02b`) | No |
| `sample/` | Reservada para una muestra pequeña con semilla fija; hoy está vacía. Las pruebas usan `tests/datos_mini.py` | Sí (solo `.gitkeep`) |

`.gitignore` excluye todo lo de `raw/` salvo las partes congeladas, y todo lo de `interim/` y `processed/`.

## Cómo obtener los datos

`carga.cargarSlim()` busca en `data/raw/`, en este orden: `steam_games_slim.parquet`, `steam_parte_*.parquet` y
`steam_games.csv`. Elige **una** de estas formas.

### Opción 1 (recomendada): las partes del repositorio

Las 8 partes de la versión congelada ya están en `data/raw/`, guardadas con Git LFS (`.gitattributes` manda los
`*.parquet` a LFS). Si después de clonar los archivos pesan unos cuantos bytes, son los punteros de LFS y faltan los datos:

```bash
git lfs install
git lfs pull
```

### Opción 2: el parquet congelado desde un dataset privado de Kaggle

Es el mismo archivo, compartido como dataset privado `steam-games-slim` (A-008).

1. **Quien tiene el archivo** (el notebook de Kaggle donde se creó `steam_games_slim.parquet`): *Output → New Dataset*,
   nombre `steam-games-slim`, visibilidad **Private**, y lo comparte con los demás integrantes.
2. **Cada quien** instala el cliente y su token (*Kaggle → Settings → API → Create New Token*; guarda `kaggle.json` en
   `~/.kaggle/` o, en Windows, `C:\Users\<usuario>\.kaggle\`):

```bash
pip install kaggle
kaggle datasets download -d <usuario-kaggle>/steam-games-slim -p data/raw --unzip
```

### Opción 3: el CSV público de Kaggle (versión distinta)

```bash
kaggle datasets download -d hubertsidorowicz/steam-games-dataset-daily-updates -p data/raw --unzip
```

Deja `data/raw/steam_games.csv`. `cargarSlim()` lo lee, descarta las columnas pesadas y crea los indicadores `has_*`.
**Advertencia:** ese conjunto se actualiza a diario, así que **no es la versión congelada**: los conteos pueden variar
(p. ej., la muestra de 28,708 juegos) y `verificarVersion()` avisará. Sirve para trabajar y probar, pero las cifras
finales del reporte deben salir de la versión congelada (opciones 1 o 2).

### Comprobar la versión

```bash
python -c "from steam_exito.carga import cargarSlim, verificarVersion; verificarVersion(cargarSlim())"
```

## Del archivo a la muestra de modelado

La limpieza (`pipeline.PASOS_LIMPIEZA`) y el filtro de la muestra dejan estas filas con la versión congelada. El detalle
de cada regla está en la [estrategia de limpieza](../docs/04-estrategia-limpieza.md) y las figuras en
[`notebooks/03_limpieza.ipynb`](../notebooks/03_limpieza.ipynb).

| Etapa | Juegos | Quitados | Regla |
|---|---:|---:|---|
| Archivo congelado | 151,023 | — | `cargarSlim()` |
| Fecha válida | 150,941 | 82 | Fecha vacía o inválida (A-005, A-008) |
| Precio válido | 150,939 | 2 | Precio mayor que 100,000 USD (D-004) |
| Solo videojuegos (universo limpio) | 149,384 | 1,555 | Software, videos y otros no-juegos (S1-04) |
| Lanzados hasta 2024 | 95,904 | 53,480 | Periodo de la muestra (D-002, D-033) |
| Con 50 reseñas o más (muestra) | 28,708 | 67,196 | Mínimo de reseñas (D-014) |

Si la muestra no da 28,708 juegos con `config.UMBRAL_RESENAS = 50`, hay que investigar antes de seguir
([reglas de integración](../docs/equipo/reglas-de-integracion.md), §9).

## Archivos que genera el proyecto

| Archivo | Lo genera | Cómo reproducirlo |
|---|---|---|
| `processed/steam_modelo.parquet` | `pipeline.correrPipeline(guardar=True)`: la muestra de 28,708 juegos × 103 columnas (`app_id`, `name`, `release_date`, 95 predictoras en los bloques `precio_`, `fecha_`, `ficha_`, `gen_`, `cat_`, `idi_`, `dev_` y `pub_`, y 5 del objetivo `y_`) | `python -m steam_exito.pipeline` |
| `processed/particion.parquet` | `evaluacion.particionTemporal` (S1-13): columna `conjunto` (`train`, `valid` o `test`) indexada por `app_id`; 20,098 / 4,311 / 4,299 juegos | `python -m steam_exito.pipeline` |
| `processed/grupos_desarrollador.parquet` | `pipeline.gruposDesarrollador` (S2-00): columnas `app_id` y `grupo_dev` (primer desarrollador de `parsers.aLista`, con `strip()` y `casefold()`; `sin_dev_<app_id>` si no hay); 28,708 juegos en 16,794 grupos (11,802 / 3,633 / 3,788 por conjunto). Lo usan la partición agrupada de S2-06 y el bootstrap por desarrollador de S2-07 | `python -m steam_exito.pipeline` |
| `processed/percentilesCohorte_juegos.csv` | Notebook `02b_percentiles_cohorte` | Ejecutar el notebook |
| `interim/top100.csv` | Notebook `02d_evolucion_top100`: los 100 juegos con más recomendaciones en la versión congelada | Ejecutar el notebook |
| `interim/hist.csv` | Notebook `02d_evolucion_top100`: historial mensual de reseñas descargado de Steam el 2026-11-22 | Pedirlo a Filiberto; con `descargarHistorial = True` se vuelve a consultar Steam, pero los datos cambian |

`python -m steam_exito.pipeline` corre de punta a punta sin pasos pendientes (alrededor de 1 minuto), imprime la bitácora
de filas y guarda los dos parquet. Si en el futuro falta alguna función, la omite, lo indica en «Pendientes» y guarda la
tabla sin ese bloque. Las figuras y tablas de los notebooks se guardan en `reports/figures/` y `reports/metrics/`, que sí
se versionan.

## Partición

Los índices de entrenamiento / validación / prueba salen de `evaluacion.particionTemporal` (por fecha de
lanzamiento, 70/15/15, sin aleatoriedad, D-020 y [decisión 0003](../docs/decisiones/0003-particion-temporal.md)) y se
guardan en `data/processed/particion.parquet`: entrenamiento hasta el 2021-11-01, validación hasta el 2023-08-02 y prueba
hasta el 2024-12-31.
