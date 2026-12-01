---
titulo: Diccionario de datos (§5 del reporte)
estado: borrador (S1-R2)
datos: versión congelada del 2026-11-24 (151,023 filas)
notebook: notebooks/01_carga_perfilado.ipynb
version_datos: 2026-11-24
filas: 151023
columnas: 33
actualizado: 2026-11-30
acuerdos: [A-005, A-008, D-003, D-007, D-010, D-011, D-012, D-013]
---

# Diccionario de datos

> [!note] Notas del borrador (borrar antes de entregar)
> - Las tablas 5.1 a 5.4 se numeran por sección, de acuerdo con el formato de S1-R1.
> - El diccionario original corresponde a la descarga del 19 de noviembre de 2026. La clasificación de esta sección se actualiza con el EDA unificado, el README de datos y las decisiones del Sprint 1.
> - El anexo conserva el perfilado original como referencia técnica interna; no forma parte del cuerpo de la sección 5 que se integrará al reporte final.
> - La clasificación de las 33 columnas se verificó contra `config.py` de la rama `main`.
> - [PENDIENTE] Ajustar las referencias al formato bibliográfico definitivo que acuerde el equipo (A-013).
> - [PENDIENTE] `achievements` y `has_website` se clasifican como Pre\* de forma provisional, según la propuesta de la sesión del 2026-11-30. Si no se aprueba, vuelven a Pre (Tabla 5.3: Pre 13 y Pre\* 5). Si se aprueba, hay que agregarlas a `config.VARIABLES_PRE_ASTERISCO`.

## 5. Descripción de las fuentes de datos

### 5.1 Origen y procedencia

La descripción de los campos se basa en el perfilado del equipo y la documentación de Kaggle; no se dispone de un diccionario oficial campo por campo del autor. La fuente principal del proyecto es *Steam Games Dataset – All Games*, conjunto de datos publicado por Hubert Sidorowicz en Kaggle bajo licencia MIT, según la documentación del repositorio. Integra información de dos fuentes: Steam Store, la tienda de distribución digital de videojuegos de Valve, y SteamSpy, que proporciona estimaciones y estadísticas de actividad de los juegos en Steam (Sidorowicz, s. f.). El conjunto se actualiza diariamente.

La información de la tienda permite caracterizar los juegos por su precio, géneros, categorías, idiomas, plataformas compatibles, fecha de lanzamiento, desarrolladores y distribuidores. También se dispone de señales posteriores al lanzamiento, como los conteos de reseñas positivas y negativas y las estimaciones de propietarios. Esta distinción es central para el proyecto: se busca estimar la recepción de un juego a partir de información que podría conocerse antes de su lanzamiento, no a partir de los resultados que obtiene posteriormente (§4).

El conjunto es observacional y corresponde a una instantánea del catálogo en la fecha de descarga. No constituye una serie histórica de las fichas de los juegos ni contiene una asignación experimental de sus características. Por ello, permite estudiar asociaciones predictivas, pero no identificar por sí mismo efectos causales.

### 5.2 Archivos y estructura del conjunto de datos

La unidad de registro es una aplicación de Steam, identificada por `app_id`. Aunque el interés del proyecto son los videojuegos, la fuente incluye también aplicaciones de software y otros contenidos; el filtro correspondiente se describe en la §7. El identificador es único en la tabla principal y se utiliza para relacionar registros y variables derivadas.

**Tabla 5.1.** Archivos de origen y versión de trabajo.

| Archivo | Fecha de referencia | Filas | Columnas | Uso |
|---|---|---:|---:|---|
| `steam_games.csv` | 19-nov-2026 | 150,199 | 42 | Fuente principal perfilada en el diccionario original |
| `steam_games_reviews.csv` | 19-nov-2026 | 13,568 | 3 | Archivo complementario, excluido del modelo |
| `steam_games_slim.parquet` | 24-nov-2026 | 151,023 | 33 | Versión congelada de trabajo |

Fuente: [Diccionario histórico](#anexo-técnico-diccionario-original-del-19-de-noviembre-de-2026) y [README de datos](../data/README.md).

El archivo `steam_games_reviews.csv` contiene `app_id`, `name` y `reviews`. Aunque su nombre sugiere que contiene opiniones de usuarios, la inspección del archivo del 19 de noviembre mostró que el campo `reviews` contiene citas de prensa o premios publicados en las fichas de la tienda, con cobertura de aproximadamente el 9 % de los registros. Por esta razón no se incorpora al modelo. Los conteos de reseñas de usuarios que permiten construir la variable objetivo provienen de `positive` y `negative` en el archivo principal.

Para facilitar el procesamiento y conservar una base común, se preparó una versión reducida (*slim*). Se eliminaron nueve columnas: `about_the_game`, `detailed_description`, `short_description`, `header_image`, `screenshots`, `movies`, `packages`, `tags` y `metacritic_url`. Además, `website`, `support_url`, `support_email` y `notes` se sustituyeron, respectivamente, por los indicadores `has_website`, `has_support_url`, `has_support_email` y `has_notes`. Así se pasó de 42 a 33 columnas sin que esta reducción de dimensionalidad constituyera un filtro de registros. El archivo resultante conserva los campos necesarios para construir el objetivo y los bloques de predictores previstos, sin incorporar textos libres, imágenes ni etiquetas de usuarios.

### 5.3 Versionado y reproducibilidad

La actualización diaria del conjunto de Kaggle produjo diferencias entre los análisis exploratorios individuales. Cada integrante trabajó inicialmente con una descarga distinta; por tanto, los conteos y las estadísticas descriptivas no correspondían al mismo universo.

**Tabla 5.2.** Número de registros de las descargas utilizadas en los análisis exploratorios individuales.

| Descarga | Registros |
|---|---:|
| 1 | 145,257 |
| 2 | 150,199 |
| 3 | 150,643 |
| 4 | 151,023 |

Fuente: [Análisis exploratorio unificado, §1](03-analisis-exploratorio.md). Las descargas se presentan en orden ascendente de tamaño.

Las diferencias no son únicamente de tamaño: una actualización puede incorporar aplicaciones y modificar atributos o conteos de reseñas de las que ya existían. Por ejemplo, los análisis individuales reportaron entre 62,178 y 67,929 juegos sin reseñas. Si se mezclaran estas versiones, las comparaciones entre resultados y las particiones de evaluación podrían dejar de ser reproducibles.

Para resolver el problema se adoptó la descarga del **24 de noviembre de 2026** como fuente única del proyecto (A-008, que cierra A-005). Su versión reducida contiene 151,023 registros y 33 columnas; la última fecha de lanzamiento registrada en la configuración es el 24 de noviembre de 2026. Los datos se almacenan en `data/raw/` como `steam_games_slim.parquet` o como ocho partes (`steam_parte_1.parquet` a `steam_parte_8.parquet`). Las ocho partes están versionadas en el repositorio con Git LFS (A-020, PR #23), así que después de clonarlo hay que ejecutar `git lfs install` y `git lfs pull` para descargar su contenido; sin ese paso, los archivos son solo punteros de unos cuantos bytes.

La función `cargarSlim()` centraliza la lectura y `verificarVersion()` comprueba la correspondencia con la versión congelada. La configuración y el README registran las huellas de referencia:

- SHA-256 del parquet original: `eb64467236ae174808e76ff94e8f9304bcc0ad7faec756c2bc9099cb49431992`.
- Huella de `app_id`: `337e875fa555995e2668a38019fe3c5bb4567418c2e92dd09c166d0a9c9d0cd3`.

La huella de identificadores permite comprobar el universo de aplicaciones, mientras que el SHA-256 identifica el archivo original de referencia. La congelación evita cambios de fuente durante el desarrollo; no convierte, sin embargo, los valores actuales de la tienda en valores históricos al lanzamiento. Las cifras de la versión del 19 de noviembre se conservan únicamente como antecedente documental. Los resultados del reporte deben calcularse sobre la versión congelada.

### 5.4 Disponibilidad temporal y diccionario de variables

La disponibilidad temporal de cada columna determina su admisibilidad como predictor. Se retoman las convenciones del diccionario original, con la clasificación de la versión reducida del EDA unificado y las decisiones D-010 y D-012. Se distingue entre el momento en que un atributo podría conocerse y el momento en que se observó su valor.

**Tabla 5.3.** Clasificación de las 33 columnas según disponibilidad temporal.

| Momento | Columnas | Definición y uso |
|---|---:|---|
| Id | 4 | Identificadores y metadatos de disponibilidad de fuentes; llave, control o descarte |
| Pre | 11 | Atributos que pueden conocerse antes del lanzamiento; candidatos a predictores, filtros o variables derivadas |
| Pre\* | 7 | Atributos cuyo valor en la instantánea pudo cambiar después del lanzamiento; uso condicionado o descarte |
| Post | 11 | Resultados posteriores al lanzamiento; objetivo, validación descriptiva o descarte |
| **Total** | **33** | |

Fuente: elaboración propia con base en el [diccionario histórico](#anexo-técnico-diccionario-original-del-19-de-noviembre-de-2026), el [EDA unificado](03-analisis-exploratorio.md) y el [plan del Sprint 1](equipo/sprint-1-tareas.md). El EDA agrupa como Pre, identificadores e indicadores 17 columnas; aquí se separan los cuatro campos Id. [PENDIENTE] `achievements` y `has_website` pasan de Pre a Pre\* de forma provisional (EDA, §8); si la propuesta no se aprueba, el reparto vuelve a Pre 13 y Pre\* 5.

**Tabla 5.4.** Diccionario de las columnas de la versión congelada y su rol previsto.

| Columna | Tipo conceptual | Descripción | Momento | Rol |
|---|---|---|---|---|
| `app_id` | Entero | Identificador de aplicación | Id | Llave |
| `name` | Texto | Nombre del título | Id | Identificación y revisión de registros; no predictor |
| `steam_store_available` | Booleano | Disponibilidad de datos de Steam Store | Id | Control de calidad / filtro |
| `steam_spy_available` | Booleano | Disponibilidad de datos de SteamSpy | Id | Control de fuente / descarte |
| `release_date` | Fecha | Fecha de lanzamiento | Pre | Filtro, cohorte, partición y predictores de calendario |
| `price_status` | Categórico | Estado del precio (gratuito, de pago o no disponible) | Pre | Filtro / control; no predictor independiente |
| `developers` | Lista | Estudios desarrolladores | Pre | Predictoras de historial derivadas |
| `publishers` | Lista | Distribuidores o editores | Pre | Predictoras de historial y autopublicación derivadas |
| `genres` | Multicategórico | Géneros, etiquetas comerciales y otros grupos | Pre | Predictoras derivadas y filtro de no-juegos |
| `achievements` | Conteo | Número de logros | Pre\* [PENDIENTE] | Predictoras derivadas con reserva |
| `windows` | Booleano | Compatibilidad con Windows | Pre | Solo dentro de `ficha_n_plataformas`; no es predictora individual |
| `mac` | Booleano | Compatibilidad con macOS | Pre | Predictora |
| `linux` | Booleano | Compatibilidad con Linux | Pre | Predictora |
| `has_website` | Booleano | Presencia de sitio web | Pre\* [PENDIENTE] | Predictora con reserva |
| `has_support_url` | Booleano | Presencia de página de soporte | Pre | Predictora |
| `has_support_email` | Booleano | Presencia de correo de soporte | Pre | Predictora |
| `has_notes` | Booleano | Presencia de aviso de contenido | Pre | Predictora |
| `price` | Decimal (USD) | Precio observado en la fecha de descarga | Pre\* | Predictoras derivadas con reserva |
| `categories` | Multicategórico | Funciones y características de Steam | Pre\* | Predictoras derivadas con reserva; excluye Trading Cards |
| `dlc_count` | Conteo | Número actual de contenidos descargables asociados | Pre\* | Descartar por riesgo de fuga (D-012) |
| `supported_languages` | Lista / HTML | Idiomas de interfaz o subtítulos | Pre\* | Predictoras derivadas con reserva |
| `full_audio_languages` | Lista | Idiomas con doblaje completo | Pre\* | Predictoras derivadas con reserva |
| `estimated_owners` | Rango ordinal | Intervalo estimado de propietarios | Post | Validación descriptiva, no predictor |
| `positive` | Conteo | Reseñas positivas de usuarios | Post | Construcción del objetivo |
| `negative` | Conteo | Reseñas negativas de usuarios | Post | Construcción del objetivo |
| `recommendations` | Conteo | Recomendaciones registradas en la tienda | Post | Validación descriptiva, no predictor |
| `peak_ccu` | Conteo | Pico de jugadores simultáneos reportado | Post | Descartar |
| `metacritic_score` | Numérico | Calificación de Metacritic | Post | Validación descriptiva potencial; excluido como predictor |
| `user_score` | Numérico | Calificación de usuarios | Post | Descartar |
| `average_playtime_forever` | Minutos | Tiempo medio histórico de juego | Post | Descartar |
| `median_playtime_forever` | Minutos | Mediana histórica del tiempo de juego | Post | Descartar |
| `average_playtime_2weeks` | Minutos | Tiempo medio de juego en las últimas dos semanas | Post | Descartar |
| `median_playtime_2weeks` | Minutos | Mediana del tiempo de juego en las últimas dos semanas | Post | Descartar |

Fuente: elaboración propia con base en los documentos citados en la Tabla 5.3 y el [planteamiento del problema, §4.4](01-planteamiento.md). Los tipos son conceptuales, no necesariamente los tipos físicos de pandas antes de la limpieza. Los roles describen el uso previsto en el Sprint 1, no la selección definitiva de predictores.

De las columnas Pre, los identificadores de estudios no se codifican directamente: su alta cardinalidad motiva el uso de variables de historial previo. La fecha de lanzamiento permite obtener mes y día de la semana, además de definir cohortes y particiones; ni el año ni la antigüedad se incorporan como predictores directos (D-013). Los conteos `positive` y `negative` se reservan para construir la variable objetivo principal `y_pct_pos`, definida en la §4.3 como la proporción de reseñas positivas entre el total de reseñas. El volumen de reseñas es una medida complementaria de tracción, no una variable predictora del mismo juego.

### 5.5 Fuga de información y limitaciones de las fuentes

La principal restricción temporal es que los atributos de la ficha se observaron en la fecha de descarga, no necesariamente al lanzamiento. Un estudio puede ampliar los idiomas, modificar el precio o agregar categorías tras observar la recepción del juego. En el EDA (§8), los logros y el sitio web son más frecuentes en los juegos más antiguos, lo que sugiere que también se acumulan después del lanzamiento; por eso se tratan de forma provisional como Pre\* [PENDIENTE]. Las columnas Pre\* representan este riesgo de fuga de información. Conforme a D-010, se incorporarán con reserva las variables admisibles de este grupo y se comparará el desempeño de modelos con y sin ellas mediante ablación. `dlc_count` (D-012) y la categoría Steam Trading Cards se excluyen por su dependencia potencial del desempeño posterior al lanzamiento. Las columnas Post tampoco se usan como predictoras (D-012).

El mismo criterio exige cautela con los demás atributos de la ficha y con el historial de estudios: que un dato se clasifique como Pre no demuestra que su valor actual estuviera disponible entonces. Para el historial se consideran únicamente juegos anteriores que satisfacen las condiciones de madurez y volumen de reseñas (D-011). Dado que las reseñas provienen de una instantánea y no de un historial de observaciones fechadas, esta restricción reduce el riesgo temporal, pero no demuestra que los conteos observados coincidan con los disponibles en la fecha de cada lanzamiento.

La fuente presenta, además, formatos heterogéneos, valores faltantes y códigos que representan ausencia de información. No todos los ceros tienen el mismo significado: un precio de cero puede identificar un juego gratuito, mientras que un cero en ciertos indicadores de actividad puede significar que la fuente no dispone del dato. En los idiomas, una lista vacía de doblaje puede indicar ausencia de audio completo y no equivale necesariamente a un dato desconocido. El tratamiento de estos casos se desarrolla en las §§6 y 7.

Finalmente, el dataset no contiene ventas verificadas, ingresos, presupuestos de marketing, seguidores ni listas de deseos previas al lanzamiento. Los intervalos de propietarios de SteamSpy son estimaciones, no transacciones observadas. Por ello, el objetivo mide recepción entre quienes publican reseñas y no éxito comercial directo. El umbral de reseñas de la muestra restringe también el alcance de las conclusiones a juegos con suficiente tracción. Estas limitaciones deben tenerse presentes al interpretar el desempeño predictivo y formular recomendaciones.

## Referencias

- Sidorowicz, H. (s. f.). *Steam Games Dataset – All Games* [Conjunto de datos]. Kaggle. https://www.kaggle.com/datasets/hubertsidorowicz/steam-games-dataset-daily-updates (versión de trabajo descargada el 24 de noviembre de 2026).
- Documentación del proyecto: [Diccionario histórico](#anexo-técnico-diccionario-original-del-19-de-noviembre-de-2026), [Análisis exploratorio de datos](03-analisis-exploratorio.md), [Planteamiento del problema](01-planteamiento.md), [README de datos](../data/README.md) y [Sprint 1](equipo/sprint-1-tareas.md).

---

## Anexo técnico: diccionario original del 19 de noviembre de 2026

> [!warning] Referencia histórica, no incorporar al cuerpo del reporte final
> El contenido siguiente conserva el perfilado original de 150,199 filas y 42 columnas. Sus cifras, roles, clasificaciones temporales, notas de almacenamiento y pendientes corresponden a esa etapa del proyecto; pueden haber sido sustituidos por acuerdos posteriores. Para la versión vigente y los roles previstos del Sprint 1, consultar la sección 5 de este documento y el [README de datos](../data/README.md).

Describe las 42 columnas de `steam_games.csv` y las 3 de `steam_games_reviews.csv`. Para cada una dice qué contiene, si se conoce antes del lanzamiento y qué papel tendrá en el modelo. Lo que se hace con cada columna está en [Estrategia de limpieza](04-estrategia-limpieza.md), y las variables que se derivan de ellas en [Ingeniería de variables](05-ingenieria-variables.md).

### Fuente

| Atributo | Valor |
|---|---|
| Conjunto | Steam Games Dataset – All Games |
| Autor | Hubert Sidorowicz |
| URL | <https://www.kaggle.com/datasets/hubertsidorowicz/steam-games-dataset-daily-updates> |
| Licencia | MIT |
| Origen de los datos | Steam Store y SteamSpy (columnas `steam_store_available` y `steam_spy_available`) |
| Frecuencia de actualización | Diaria |
| Versión usada | Descarga del 2026-11-19 (archivos fechados 2026-11-19 03:40) |
| Ubicación local | `data/raw/` (no se versiona; ver [data/README.md](../data/README.md)) |

> [!info] Cómo se construyó este diccionario
> Los tipos, conteos, porcentajes y rangos se calcularon leyendo los CSV completos con pandas. El autor no publica un diccionario oficial campo por campo, así que las descripciones se infieren del nombre de cada columna, de su contenido y de la descripción del dataset en Kaggle.

### Archivos

| Archivo | Tamaño | Filas | Columnas | Llave |
|---|---:|---:|---:|---|
| `steam_games.csv` | 1.14 GB | 150,199 | 42 | `app_id` (único, sin duplicados) |
| `steam_games_reviews.csv` | 4.9 MB | 13,568 | 3 | `app_id` (todos existen en `steam_games.csv`) |

Los dos archivos se unen por `app_id`.

### Convenciones

#### Momento

Indica cuándo se conoce el dato. Es el criterio central del proyecto, porque solo se pueden usar como predictores los factores disponibles antes del lanzamiento.

| Momento | Significado | Uso en el modelo |
|---|---|---|
| **Id** | Identificador o metadato de la fuente | Llave o filtro; sin valor predictivo |
| **Pre** | Se conoce antes del lanzamiento | Candidata a predictora |
| **Pre\*** | Se conoce antes, pero el valor guardado es el actual de la tienda al 2026-11-19 y pudo cambiar después del lanzamiento | Predictora con reserva; se documenta como limitación |
| **Post** | Se genera después del lanzamiento | Variable objetivo, validación o descarte por fuga de información |

#### Rol

| Rol | Significado |
|---|---|
| **Predictora** | Entra al modelo, directamente o mediante variables derivadas |
| **Objetivo** | Se usa para construir la variable a predecir |
| **Validación** | Solo sirve para contrastar resultados |
| **Filtro** | Se usa para quitar filas y después se elimina |
| **Llave** | Identifica el registro |
| **Descartar** | No se usa |

#### Faltantes y «sin dato»

- **% faltantes** cuenta celdas nulas, en blanco, `[]` o `{}` sobre las 150,199 filas.
- En las columnas marcadas con **⁰**, la fuente usa un valor para indicar que no tiene información, y ese valor también cuenta como faltante:
  - `0` en `recommendations`, `peak_ccu`, `metacritic_score`, `user_score` y los cuatro tiempos de juego.
  - El rango `0 - 0` en `estimated_owners`.
- En las demás columnas el `0` es un valor real: `price` = gratis, `positive` y `negative` = sin reseñas, `achievements` = sin logros, `dlc_count` = sin DLC.
- Las columnas de tipo lista o diccionario vienen como texto JSON y se convierten con `json.loads`.
- Al leer el CSV hay que usar `keep_default_na=False, na_values=[""]`. Si no, pandas convierte en nulos el juego llamado «NULL» y una nota con el texto «None».

### Variables de `steam_games.csv`

| # | Columna | Tipo | Descripción | Momento | Rol | % faltantes | Notas |
|---:|---|---|---|---|---|---:|---|
| 1 | `app_id` | Entero | Identificador de la aplicación en Steam | Id | Llave | 0.00 % | Rango 10 – 5,547,990. Único. Une con `steam_games_reviews.csv`. |
| 2 | `name` | Texto | Nombre del juego | Id | Filtro | 0.01 % | 15 vacíos reales. Espacios al inicio y Unicode raro. Sirve para marcar lo que no es juego (Soundtrack, Demo, Playtest, SDK). |
| 3 | `release_date` | Fecha (`AAAA-MM-DD`) | Fecha de lanzamiento | Pre | Predictora y filtro | 0.05 % | Rango 1997-06-30 – 2026-11-18. Define la cohorte (año de lanzamiento) y el filtro de antigüedad. 2026 es el año con más registros (28,168). |
| 4 | `price` | Decimal (USD) | Precio actual | Pre\* | Predictora | 0.95 % | Valor al 2026-11-19, no el de lanzamiento; puede incluir descuentos. 28,651 en 0 (gratis). Mediana 4.99, p99 49.99. Máximo atípico de 107,500. Los vacíos coinciden con `price_status = unavailable`. |
| 5 | `price_status` | Categórico | Estado del precio | Pre | Filtro | 0.00 % | `paid` 120,128 · `free` 28,651 · `unavailable` 1,420. Redundante con `price`. |
| 6 | `estimated_owners` ⁰ | Categórico ordinal (rango) | Rango estimado de propietarios (SteamSpy) | Post | Validación | 14.04 % | 21,089 en `0 - 0`. Dos formatos para el mismo rango (`0 - 20000` y `0 .. 20,000`): 26 cadenas para 14 rangos reales. El equipo la considera poco confiable como objetivo. Ver [Rangos de `estimated_owners`](#rangos-de-estimated_owners). |
| 7 | `developers` | Lista JSON | Estudios desarrolladores | Pre | Predictora (derivadas) | 5.63 % | 94,963 desarrolladores distintos: no se usa el nombre directamente, sino historial previo (juegos anteriores, éxito promedio). Nombres escritos de varias formas y valores `[" "]`. |
| 8 | `publishers` | Lista JSON | Distribuidores | Pre | Predictora (derivadas) | 5.89 % | Unos 80,000 distintos. Permite distinguir autopublicación de distribuidor externo. |
| 9 | `genres` | Lista JSON multicategórica | Géneros oficiales de Steam | Pre | Predictora y filtro | 5.62 % | 43 valores. Dos formatos: lista de textos (87,555) u objetos `{"id","description"}` (54,210). Hay géneros traducidos, géneros de software y etiquetas comerciales. Ver [Géneros](#géneros-genres). |
| 10 | `categories` | Lista JSON multicategórica | Características de Steam (Single-player, Co-op, logros, controles…) | Pre | Predictora | 5.97 % | 98 valores. Mismos dos formatos que `genres` (87,317 / 53,920). Claves sin traducir (`#category_…`). Steam Trading Cards se excluye porque Steam la activa por ventas. |
| 11 | `tags` | Lista o diccionario JSON | Etiquetas de la comunidad (SteamSpy) | Pre\* / Post | Descartar | 44.42 % | 459 valores. Lista (48,162) o `{etiqueta: votos}` (35,320). Las asignan los usuarios después del lanzamiento: riesgo de fuga. Solo para análisis descriptivo. |
| 12 | `positive` | Entero | Reseñas positivas de usuarios | Post | Objetivo | 0.00 % | 46 % en 0 (valor real). Mediana 1, máximo 7,642,084. Muy sesgada. |
| 13 | `negative` | Entero | Reseñas negativas de usuarios | Post | Objetivo | 0.00 % | 55 % en 0 (valor real). Máximo 1,173,003. 67,108 juegos no tienen ninguna reseña. |
| 14 | `recommendations` ⁰ | Decimal (conteo) | Recomendaciones totales en la tienda | Post | Validación | 85.10 % | 52,077 nulos + 75,737 ceros. El mínimo distinto de 0 es 101, lo que sugiere que Steam solo publica la cifra a partir de 100 (valor censurado; umbral por confirmar en una fuente primaria). |
| 15 | `peak_ccu` ⁰ | Entero | Pico de jugadores simultáneos del día anterior (SteamSpy) | Post | Descartar | 86.89 % | 130,511 ceros. 414 juegos con más de 1,000 reseñas positivas tienen pico 0. No es el pico del lanzamiento. |
| 16 | `metacritic_score` ⁰ | Decimal (0–100) | Calificación de Metacritic | Post | Validación | 97.14 % | 61,407 nulos + 84,493 ceros. Los 4,299 valores reales (6 – 97) coinciden con las filas que tienen `metacritic_url`. Sesgada a títulos grandes. |
| 17 | `user_score` ⁰ | Entero (0–100) | Calificación de usuarios | Post | Descartar | 99.95 % | Solo 69 valores reales (37 – 100). |
| 18 | `average_playtime_forever` ⁰ | Entero (minutos) | Tiempo medio de juego histórico | Post | Descartar | 93.86 % | 140,973 ceros: SteamSpy no tiene muestra de jugadores. Máximo atípico de 359,665 min. |
| 19 | `median_playtime_forever` ⁰ | Entero (minutos) | Mediana histórica del tiempo de juego | Post | Descartar | 93.86 % | Mismas filas en 0 que el promedio. |
| 20 | `average_playtime_2weeks` ⁰ | Entero (minutos) | Tiempo medio en las últimas 2 semanas | Post | Descartar | 98.78 % | Depende de la fecha de descarga. |
| 21 | `median_playtime_2weeks` ⁰ | Entero (minutos) | Mediana en las últimas 2 semanas | Post | Descartar | 98.78 % | Depende de la fecha de descarga. |
| 22 | `short_description` | Texto | Descripción breve de la tienda | Pre | Predictora | 5.55 % | Longitud 1 – 342. Caracteres de control al inicio y emojis. Apta para longitud o NLP. |
| 23 | `about_the_game` | Texto (HTML) | Sección «Acerca del juego» | Pre | Predictora | 5.61 % | Hasta 91,113 caracteres. Mezcla HTML y marcadores como `[figure 1]`. |
| 24 | `detailed_description` | Texto (HTML) | Descripción detallada | Pre | Descartar | 5.59 % | Casi idéntica a `about_the_game`. |
| 25 | `notes` | Texto | Aviso de contenido para adultos | Pre | Predictora | 81.52 % | El vacío es esperado: solo los juegos con contenido maduro tienen aviso. |
| 26 | `achievements` | Decimal (conteo) | Número de logros definidos | Pre | Predictora | 17.46 % | 44,047 en 0; mediana 9. Máximo atípico de 10,979. Viene como decimal aunque es un conteo. |
| 27 | `dlc_count` | Entero | Número de DLC asociados | Pre\* | Descartar | 0.00 % | 85 % en 0; máximo 3,966. Los DLC se publican después y siguen al éxito: fuga. |
| 28 | `packages` | Lista JSON | Paquetes y suscripciones de compra | Pre\* | Descartar | 19.32 % | Lista de IDs (56,862) u objetos con `title`, `subs` y `price` (64,323). Valor actual y poco informativo. |
| 29 | `supported_languages` | Lista JSON o texto HTML | Idiomas de interfaz o subtítulos | Pre | Predictora | 5.59 % | Unos 102 idiomas oficiales (hasta 103 con variantes). Lista JSON (87,541) o HTML con `<strong>*</strong>` para el audio completo (54,292). Restos HTML, claves `#lang_…` y nombres traducidos. |
| 30 | `full_audio_languages` | Lista JSON | Idiomas con doblaje completo | Pre | Predictora | 78.49 % | 54,160 nulos (las filas en formato HTML de `supported_languages`, donde el audio va marcado con `*`) + 63,729 listas vacías (sin doblaje, valor real). |
| 31 | `windows` | Booleano | Disponible en Windows | Pre | Descartar | 0.01 % | Casi constante: True 150,119 · False 66. |
| 32 | `mac` | Booleano | Disponible en macOS | Pre | Predictora | 0.01 % | True 25,406 (16.9 %). Se lee como texto por 14 vacíos. |
| 33 | `linux` | Booleano | Disponible en Linux | Pre | Predictora | 0.01 % | True 19,265 (12.8 %). Mismo problema de tipo que `mac`. |
| 34 | `header_image` | Texto (URL) | Imagen de cabecera de la tienda | Pre | Descartar | 0.06 % | El parámetro `?t=` guarda la fecha de la última actualización de la imagen (fuga temporal). |
| 35 | `screenshots` | Lista JSON | Capturas de pantalla | Pre\* | Predictora | 4.02 % | Lista de URL (79,170) u objetos con `path_thumbnail` y `path_full` (64,986). Se usa el conteo. Refleja las capturas actuales. |
| 36 | `movies` | Lista JSON (objetos) | Tráileres | Pre\* | Predictora | 57.78 % | El vacío significa sin tráiler (valor real). Celdas de hasta 36 KB. Se usa el conteo. |
| 37 | `website` | Texto (URL) | Sitio web oficial | Pre | Predictora | 61.69 % | URL sin protocolo en algunos casos. Se usa como indicador. |
| 38 | `support_url` | Texto (URL) | Página de soporte | Pre | Predictora | 57.29 % | Valores basura: espacios y texto en lugar de URL («없음»). |
| 39 | `support_email` | Texto (correo) | Correo de soporte | Pre | Predictora | 16.85 % | Tabuladores, espacios y Unicode estilizado (𝗰𝗼𝗺). |
| 40 | `metacritic_url` | Texto (URL) | Ficha en Metacritic | Post | Descartar | 97.14 % | Redundante con `metacritic_score`. |
| 41 | `steam_store_available` | Booleano | Se obtuvieron datos de la Steam Store | Id | Filtro | 0.00 % | True 150,185 · False 14. Las 14 filas en False coinciden con los vacíos de `windows`, `mac` y `linux`. |
| 42 | `steam_spy_available` | Booleano | Se obtuvieron datos de SteamSpy | Id | Descartar | 0.00 % | Constante (siempre True) en esta versión. |

### Variables de `steam_games_reviews.csv`

| # | Columna | Tipo | Descripción | Momento | Rol | % faltantes | Notas |
|---:|---|---|---|---|---|---:|---|
| 1 | `app_id` | Entero | Identificador del juego (llave foránea) | Id | Llave | 0.00 % | 13,568 valores únicos; todos existen en `steam_games.csv`. |
| 2 | `name` | Texto | Nombre del juego | Id | Descartar | 0.00 % | Redundante con el archivo principal. |
| 3 | `reviews` | Texto | Citas de prensa o premios que el estudio publica en su página | Pre\* | Descartar | 0.00 % | No son reseñas de usuarios. Longitud mediana 273, máxima 2,913. Cubre solo el 9 % de los juegos. |

> [!warning] Diferencia con la descripción de Kaggle
> Kaggle dice que este archivo trae hasta 100 reseñas en inglés por juego, en JSON. En la versión descargada (2026-11-19), `reviews` es texto plano con citas de prensa, una fila por juego.

### Valores categóricos

#### Rangos de `estimated_owners`

Las 26 cadenas del CSV se reducen a 14 rangos ordinales. Los conteos suman los dos formatos.

| Nivel | Rango | Juegos |
|---:|---|---:|
| 0 | `0 - 0` (sin dato) | 21,089 |
| 1 | 0 – 20K | 103,478 |
| 2 | 20K – 50K | 11,415 |
| 3 | 50K – 100K | 5,371 |
| 4 | 100K – 200K | 3,469 |
| 5 | 200K – 500K | 2,863 |
| 6 | 500K – 1M | 1,160 |
| 7 | 1M – 2M | 728 |
| 8 | 2M – 5M | 405 |
| 9 | 5M – 10M | 126 |
| 10 | 10M – 20M | 51 |
| 11 | 20M – 50M | 31 |
| 12 | 50M – 100M | 9 |
| 13 | 100M – 200M | 4 |

El rango 100M – 200M solo aparece en el formato con puntos (`100,000,000 .. 200,000,000`).

#### Géneros (`genres`)

Según el acuerdo de la sesión del 2026-11-22, los géneros se separan en tres grupos, porque las etiquetas comerciales son independientes del tipo de juego:

| Grupo | Valores | Tratamiento |
|---|---|---|
| Géneros de juego | Action, Adventure, Casual, Simulation, Strategy, RPG, Sports, Racing, Massively Multiplayer | Predictoras (multi-hot) |
| Etiquetas comerciales | Indie, Early Access, Free To Play | Predictoras separadas de los géneros |
| Aviso de contenido | Violent, Gore, Nudity, Sexual Content | Indicador de contenido maduro |
| Software y no juegos | Utilities, Design & Illustration, Animation & Modeling, Education, Video Production, Game Development, Audio Production, Software Training, Photo Editing, Web Publishing, Accounting, Movie, Documentary, Episodic, Short, Tutorial, 360 Video | Filtro: se quitan los títulos cuyos únicos géneros son de este grupo |
| Variantes traducidas | Aventure, Occasionnel, インディー, 早期アクセス, Strategie, Gratuit, Indépendant, Stratégie, Aventura, Simuladores | Se mapean al nombre en inglés |

Education, Episodic y Short quedan en el filtro solo cuando son el único género; si acompañan a un género de juego, el título se conserva. Las listas completas de categorías, etiquetas e idiomas con sus frecuencias están en la nota «Perfil de columnas – steam_games.csv».

### Resumen por momento y rol

| Momento | Columnas | Predictora | Objetivo | Validación | Filtro / llave | Descartar |
|---|---:|---:|---:|---:|---:|---:|
| Id | 4 | 0 | 0 | 0 | 3 | 1 |
| Pre | 20 | 16 | 0 | 0 | 1 | 3 |
| Pre\* | 6 | 3 | 0 | 0 | 0 | 3 |
| Post | 12 | 0 | 2 | 3 | 0 | 7 |
| **Total** | **42** | **19** | **2** | **3** | **4** | **14** |

`tags` se cuenta como Pre\* y `release_date` como predictora, aunque también funciona como filtro. Hay dos cambios respecto a la estrategia de limpieza: `estimated_owners` pasa de objetivo a validación, por el acuerdo de usar la proporción de reseñas positivas como variable objetivo, y `price_status` queda como filtro, porque `price` ya contiene la información de gratis o de pago.

### Variable objetivo

La variable objetivo acordada es la proporción de reseñas positivas:

$$
\text{positiveRatio} = \frac{positive}{positive + negative}
$$

El volumen \( $\log(1 + positive + negative)$ \) queda como medida complementaria de alcance. Las dos se construyen solo con juegos de las cohortes acordadas (se excluyen 2025 y 2026). Los detalles están en [0001 Variable objetivo](decisiones/0001-variable-objetivo.md) y [0002 Mínimo de reseñas](decisiones/0002-minimo-de-resenas.md).

### Problemas de calidad

1. **Formatos mezclados**: `genres`, `categories`, `screenshots`, `supported_languages`, `tags`, `packages` y `estimated_owners` traen dos estructuras distintas, probablemente de dos versiones del proceso de recolección. En `categories` el cambio ocurre alrededor de 2019.
2. **Ceros que significan «sin dato»** en las nueve columnas marcadas con ⁰.
3. **Instantánea, no historia**: precio, DLC, capturas, tráileres y etiquetas reflejan la tienda al 2026-11-19, no el día del lanzamiento (columnas Pre\*).
4. **Juegos recientes**: muchos títulos de 2025 y 2026 aún no acumulan reseñas.
5. **No todo es videojuego**: hay software y contenido audiovisual.
6. **Valores atípicos**: `price` = 107,500, `achievements` = 10,979, `dlc_count` = 3,966 y `average_playtime_forever` = 359,665.
7. **Columnas constantes o casi vacías**: `steam_spy_available`, `windows`, `user_score` y `metacritic_url`.
8. **Alta cardinalidad**: `developers` y `publishers` no pueden codificarse directamente.

### Pendientes

- [ ] Auditar una muestra de juegos de 2021–2024 con cero reseñas contra la tienda para saber si son ceros reales o datos sin actualizar.
- [ ] Confirmar en una fuente primaria el umbral de publicación de `recommendations`.
- [ ] Medir el porcentaje de filas en que `detailed_description` es idéntica a `about_the_game`.
- [ ] Contar cuántas filas quita el filtro de software.
- [ ] Decidir si `mac` y `linux` se conservan, después del análisis por plataforma (pregunta abierta de la sesión del 2026-11-22).
