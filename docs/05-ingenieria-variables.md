---
titulo: Preparación e ingeniería de variables (§7 del reporte)
estado: borrador
notebook: notebooks/03_limpieza.ipynb, notebooks/04_ingenieria_variables.ipynb
codigo: src/steam_exito/, scripts/generar_figuras_reporte.py
actualizado: 2026-12-05
acuerdos: [A-003, A-008, D-002, D-003, D-004, D-005, D-010, D-011, D-012, D-013, D-014, D-027, D-033, D-034, D-035, D-036]
---

# 7. Preparación e ingeniería de variables

> **NOTAS PARA ALEJANDRA (borrar antes de entregar)**
> - Borrador del issue S1-R4. Estructura: §7.1 a §7.9 más referencias.
> - Numeración de tablas y figuras: «7.x» para no chocar con las Figuras 1 a 15 de la §6. Tablas 7.1 a 7.4; Figuras 7.1 a 7.5.
> - Las figuras se generan con `python scripts/generar_figuras_reporte.py` (la 7.4 la genera `scripts/generar_sensibilidad.py`, S1-12).
> - Las referencias bibliográficas están citadas de memoria: verifica los datos y dales el formato que pidan los lineamientos.
> - Los textos de §7.2 resumen `docs/04-estrategia-limpieza.md` (S1-01, Filiberto); no se contradicen con él. §7.5 describe bloques de otros integrantes: que cada responsable valide su subsección.

---

## 7.1 Visión general del proceso

El objetivo del proyecto es identificar qué factores, conocidos antes del lanzamiento, se asocian con una mayor proporción de reseñas positivas en un juego nuevo de Steam. Para responderlo, los datos originales (una fotografía de la tienda con 151,023 juegos y 33 columnas, versión congelada del 24 de noviembre de 2026) pasan por cuatro etapas que ejecuta de forma secuencial el módulo `pipeline.py`:

1. **Limpieza** (§7.2): pasos que reciben una tabla y devuelven otra, y que pueden quitar filas, corregir tipos y marcar valores sin dato.
2. **Construcción de bloques de variables** (§7.5): cada bloque recibe la tabla limpia y devuelve columnas numéricas o booleanas con un prefijo propio, una fila por juego.
3. **Definición del objetivo y de la muestra** (§7.3 y §7.4): se construye la variable a predecir y se filtran los juegos con evidencia suficiente.
4. **Partición temporal** (§7.7): se asignan los juegos a entrenamiento, validación y prueba por fecha de lanzamiento.

Cada paso queda registrado en una bitácora con el número de filas antes y después, lo que permite reconstruir el embudo de la Tabla 7.1 y auditar cualquier cifra. Las funciones son puras (no leen ni escriben archivos ni modifican su entrada) y cada una cuenta con pruebas automáticas sobre una tabla de juguete con casos atípicos (fechas inválidas, precios extremos, no-juegos, formatos mezclados y juegos sin reseñas).

![Figura 7.1. Flujo de preparación de los datos](../reports/figures/03_reporte_fig7_1_pipeline.png)

*Figura 7.1. Flujo de preparación de los datos: de la versión congelada a la tabla de modelado. Las etapas de limpieza, bloques y ensamblado producen la tabla unificada; la muestra y la partición temporal definen los conjuntos de trabajo.*

---

## 7.2 Limpieza de los datos

Las cifras de esta sección se calcularon con la versión congelada, adoptada como única fuente para evitar que los análisis individuales usaran descargas distintas del mismo conjunto, que cambia a diario (acuerdo A-008). El criterio general fue eliminar un registro solo cuando su valor es imposible o falta información indispensable, y conservar los valores extremos pero posibles, que se suavizan después con transformaciones.

**Valores faltantes.** En este conjunto un faltante puede presentarse como nulo, texto vacío, lista vacía (`[]`) o un cero que significa «sin dato»; medir solo los nulos subestima el problema. Solo se eliminan las 82 filas sin fecha de lanzamiento válida, porque sin ella no es posible asignar el juego a una cohorte ni ubicarlo en la partición temporal. En el resto de las columnas el faltante se conserva como valor nulo y cada bloque de variables decide cómo tratarlo, con un indicador `*_sin_dato` cuando la ausencia tiene significado (por ejemplo, 1,291 juegos retirados de la venta no tienen precio).

**Ceros que significan «sin dato».** En nueve columnas la fuente usa el valor cero (o el rango «0 - 0» de los propietarios estimados) cuando no tiene información. Se convirtieron a nulo para que no distorsionen promedios ni correlaciones: por ejemplo, el 99.93 % de `user_score` y el 97.12 % de `metacritic_score` quedan como faltantes. Los ceros que sí son valores reales (juegos gratuitos, juegos sin logros o sin reseñas) no se modificaron. Las nueve columnas son posteriores al lanzamiento y no se usan como predictoras (D-012); se limpian porque sirven para validar y para la auditoría de fuga.

**Duplicados.** `app_id` es único, por lo que no hubo duplicados por llave. Existen fichas distintas con el mismo nombre, fecha y desarrollador (179 filas en 67 grupos), principalmente ediciones o versiones regionales de títulos de 2006 a 2015, cada una con su propia página y sus propias reseñas; fusionarlas implicaría inventar datos. Tampoco generan fuga, porque la partición temporal nunca parte un mismo día y el historial del desarrollador no cuenta los juegos del mismo día. Se decidió conservar todas las fichas (D-035).

**Valores atípicos.** Solo se eliminaron los dos registros con precio de 107,500 USD (ambos de 2026), claramente erróneos (D-004). Los demás precios altos corresponden a 2025 y 2026, que el periodo de la muestra excluye, o a programas profesionales que el filtro de no-juegos retira. Los logros (máximo de 10,979) son valores posibles y se usan en escala logarítmica.

**Tipos y formatos.** Las plataformas pasan a booleanos anulables, los logros a entero anulable y las fechas a formato de fecha con formato ISO estricto. Las columnas de listas (desarrolladores, géneros, categorías, idiomas) mezclan dos formatos de origen (lista de textos y lista de objetos), un artefacto de la recolección sin relación con la calidad del juego; por ello se leen siempre con un lector común y el formato original no se usa como variable.

**Tabla 7.1. Embudo de filas.** Cada fila indica cuántos juegos quedan tras aplicar el paso.

| Paso | Regla | Quitadas | Quedan |
|---|---|---:|---:|
| Archivo congelado (24-nov-2026) | — | — | 151,023 |
| Fecha de lanzamiento inválida | `limpiarFechas` | 82 | 150,941 |
| Precio atípico (107,500 USD) | `limpiarPrecios` (D-004) | 2 | 150,939 |
| No son videojuegos (software, video) | `quitarNoJuegos` (D-005) | 1,555 | 149,384 |
| **Universo limpio (todos los años)** | | | **149,384** |
| Lanzados después de 2024 | `filtrarMuestra` (D-002) | 53,480 | 95,904 |
| **Universo hasta 2024** | | | **95,904** |
| Menos de 50 reseñas | `filtrarMuestra` (D-014) | 67,196 | 28,708 |
| **Muestra de modelado** | | | **28,708** |

*Fuentes: `docs/03` §2, `docs/04` y la bitácora del pipeline completo; `reports/metrics/03_reporte_embudo.csv` y `reports/metrics/03_limpieza_embudo.csv`, que coinciden.*

![Figura 7.2. Embudo de filas](../reports/figures/03_reporte_fig7_2_embudo.png)

*Figura 7.2. Embudo de filas. Cada barra muestra los juegos que quedan tras el paso y, entre paréntesis, los que se quitan. La mayor reducción corresponde al periodo (juegos posteriores a 2024) y al umbral de reseñas, que definen la muestra; la limpieza propiamente dicha quita menos del 2 % de las filas.*

---

## 7.3 Variable objetivo

La pregunta de investigación se refiere a qué tan bien se recibe un juego, no a cuánto se vende. Se definió como variable objetivo principal la proporción de reseñas positivas (D-003, decisión 0001):

$$y_{\text{pct\_pos}} = \frac{\text{positivas}}{\text{positivas} + \text{negativas}}$$

La proporción es `NaN` (no cero) cuando un juego no tiene reseñas, de modo que no se confunde un juego sin evidencia con uno mal recibido. Esta medida casi no depende del volumen: su correlación de Spearman con el número de reseñas es de apenas −0.08 entre los juegos con reseñas del universo limpio, por lo que no hereda el sesgo de exposición de las métricas de volumen, que dependen de cuánto tiempo lleva el juego en la tienda (el número de reseñas, contando los juegos sin reseñas, tiene una correlación de 0.70 con la antigüedad en el universo limpio).

Como alternativas, el módulo construye cuatro variantes (todas con el prefijo `y_`, el único bloque autorizado para usar `positive` y `negative`):

- **`y_n_resenas`**: número total de reseñas, que sirve para definir la muestra.
- **`y_wilson_inf`**: límite inferior del intervalo de confianza de Wilson al 95 % (Wilson, 1927), que penaliza las proporciones calculadas con pocas reseñas:

$$\text{LI} = \frac{\hat p + \frac{z^2}{2n} - z\sqrt{\frac{\hat p(1-\hat p)}{n} + \frac{z^2}{4n^2}}}{1 + \frac{z^2}{n}}$$

  con $\hat p$ la proporción observada, $n$ el número de reseñas y $z$ el cuantil de la normal estándar. Con al menos 50 reseñas, la proporción y el límite de Wilson casi coinciden (Spearman de 0.974), lo que respalda a la proporción como objetivo principal.
- **`y_pct_cohorte`**: percentil de la proporción dentro de la cohorte de lanzamiento (el año del juego), calculado solo entre juegos con reseñas suficientes. Los años con pocos juegos se agrupan en una sola cohorte inicial (con los datos congelados, «≤ 2008»). Elimina por construcción la tendencia temporal.
- **`y_bueno`**: indicador de que el juego está en el cuartil superior de su cohorte (alrededor del 25 % de la muestra). Es el objetivo secundario de clasificación.

La distribución de la proporción en la muestra es asimétrica a la izquierda (media de 0.782, mediana de 0.817, desviación de 0.156, asimetría de −1.06; el 5 % de los juegos queda por debajo de 0.47 y el 5 % superior por encima de 0.97), por lo que conviene reportar el error absoluto medio (MAE) además de la raíz del error cuadrático medio (RMSE).

El año y la antigüedad se usan solo para formar cohortes y particionar: nunca son variables predictoras (D-013), porque el conjunto de prueba cae en años que el modelo no vio.

![Figura 7.3. Distribución de la variable objetivo](../reports/figures/03_reporte_fig7_3_objetivo.png)

*Figura 7.3. Distribución de la proporción de reseñas positivas en la muestra de modelado. La distribución es asimétrica a la izquierda: la mayoría de los juegos tiene una recepción alta y una minoría tiene proporciones muy bajas.*

---

## 7.4 Definición de la muestra

**Umbral de reseñas.** Con pocas reseñas, la proporción de positivas es muy ruidosa: la desviación de la proporción baja de 0.238 con al menos una reseña a 0.156 con al menos 50, y a partir de ahí mejora poco mientras la muestra se reduce (EDA §3.1). Se adoptaron 50 reseñas (decisión 0002: D-014 como valor por defecto, confirmado por D-034), con sensibilidad a 30 y 100. No se ponderó por número de reseñas (D-008): la muestra se define con un umbral, no con pesos.

**Periodo.** Se excluyen los juegos lanzados en 2025 y 2026 (D-002), porque aún no acumulan historial de reseñas: la proporción de juegos sin reseñas es del 77 % en 2025 y del 99 % en 2026, contra menos de 40 % en 2021 a 2024. Con ello se elimina casi todo juego con menos de 12 meses en la tienda, y el 79 % de la muestra tiene cuatro años o más. No se fijó un año inicial (decisión 0004, D-033). Se evaluó como sensibilidad el periodo desde 2019, que tiene épocas más parecidas a las actuales pero una muestra menor.

**Tabla 7.2. Sensibilidad de la muestra al umbral y al periodo (`03_sensibilidad_muestra.csv`).**

| Umbral | Periodo | Juegos | % del universo | Media de `y_pct_pos` | Desviación |
|---:|---|---:|---:|---:|---:|
| 30 | Todo | 35,378 | 36.89 | 0.776 | 0.162 |
| 30 | Desde 2019 | 20,250 | 21.11 | 0.808 | 0.146 |
| **50** | **Todo** | **28,708** | **29.93** | **0.782** | **0.156** |
| 50 | Desde 2019 | 15,823 | 16.50 | 0.814 | 0.138 |
| 100 | Todo | 21,424 | 22.34 | 0.793 | 0.148 |
| 100 | Desde 2019 | 11,394 | 11.88 | 0.821 | 0.132 |

*Fuente: `reports/metrics/03_sensibilidad_muestra.csv`. El universo (95,904 juegos) son los juegos con fecha válida y año de lanzamiento hasta 2024, sin importar el número de reseñas.*

La Tabla 7.2 muestra dos regularidades. Al subir el umbral, la media de la proporción aumenta y su dispersión disminuye: se gana estabilidad en el objetivo a costa de una muestra menor y más sesgada hacia juegos con tracción. Al restringir el periodo a 2019 o después, la media es más alta y la dispersión menor, porque la recepción promedio crece con los años (de 0.712 en 2014 a 0.834 en 2024), pero se pierde cerca de la mitad de la muestra, incluyendo todos los juegos anteriores a esa fecha.

**Sesgo de selección.** Los umbrales sesgan la muestra hacia juegos que lograron cierta tracción. La oferta crece de 2,461 lanzamientos en 2015 a 19,748 en 2024, pero la proporción que llega a 50 reseñas cae del 77 % al 16 %. Los resultados describen, por tanto, a los juegos con evidencia suficiente de recepción, no al catálogo completo; se declara como limitación en §7.9.

![Figura 7.4. Sensibilidad de la muestra](../reports/figures/03_sensibilidad_muestra.png)

*Figura 7.4. Sensibilidad del tamaño de la muestra y de la dispersión del objetivo al umbral de reseñas y al periodo.*

**Decisión final.** Con base en la Tabla 7.2, el equipo confirmó el 2026-12-03 el umbral de 50 reseñas (decisión 0002, D-034) y el periodo hasta 2024 sin año de inicio (decisión 0004, D-033); el corte desde 2019 queda como análisis de sensibilidad. Con 50 reseñas la dispersión del objetivo ya bajó casi todo lo que baja con 100 (0.156 contra 0.148), pero la muestra conserva 7,284 juegos más (28,708 contra 21,424). Empezar en 2019 reduciría la muestra a 15,823 juegos (−45 %) a cambio de una dispersión algo menor, y todos los juegos anteriores a 2019 caen en entrenamiento (el corte es el 2021-11-01), así que no comprometen la evaluación temporal.

---

## 7.5 Ingeniería de variables

Se construyeron nueve bloques de columnas, uno por prefijo: ocho de variables predictoras (95 columnas en total) y uno de la variable objetivo (`y_`, 5 columnas). Cada bloque tiene una fila por juego, columnas numéricas o booleanas, sin infinitos y sin ninguna columna posterior al lanzamiento. Los faltantes se conservan como valores nulos y, cuando la ausencia es informativa, se acompañan de un indicador `*_sin_dato`. El verificador del contrato de cada bloque rechaza las columnas con nombres de variables posteriores al lanzamiento y los prefijos incorrectos.

**Tabla 7.3. Bloques de variables.**

| Bloque | Prefijo | Variables principales | Justificación (evidencia del EDA) | Columnas |
|---|---|---|---|---:|
| Precio | `precio_` | log del precio, gratis, sin dato, rango, percentil dentro del año | Relación no lineal con la recepción (H3): 5 a 20 USD por encima de su cohorte; 40 USD o más por debajo. Es el precio actual (Pre\*) | 5 |
| Fecha | `fecha_` | mes (y su seno y coseno), día de la semana, fin de semana | El mes varía poco (rango de 0.02); sin año ni antigüedad (D-013) | 5 |
| Ficha | `ficha_` | plataformas Mac y Linux y número de plataformas (Windows no entra como variable individual, D-036), logros (log e indicador), sitio web, soporte (URL y correo), aviso adulto | Mac y Linux se asocian con mejor recepción (+0.05 frente a los juegos sin esa plataforma, descontada la cohorte); logros +0.044 con la misma comparación. Logros, sitio web y correo de soporte son Pre\* (D-027) | 9 |
| Géneros | `gen_` | indicadores de 9 géneros de juego, 3 etiquetas de marketing, aviso maduro, número de géneros y sin dato | Massively Multiplayer (−0.108) y Early Access (−0.068) los más rezagados; marketing separado de género (D-005) | 15 |
| Categorías | `cat_` | indicadores de las 42 categorías con al menos 1 % de los juegos y dos conteos | Multijugador en línea por debajo y servicios de Steam por encima de la cohorte; se excluye Steam Trading Cards | 44 |
| Idiomas | `idi_` | número de idiomas y de audios, inglés, español, chino, ruso y sin dato | Asociación débil (Spearman de 0.055 con la proporción); se conserva para contrastar H4 | 7 |
| Desarrollador | `dev_` | juegos previos, previos maduros, proporción positiva previa, sin historial | Mayor asociación de todos los predictores (Spearman de 0.474 con la proporción); cobertura del 32.5 % | 4 |
| Publisher | `pub_` | juegos previos, previos maduros, proporción positiva previa, sin historial, autopublicado y juegos publicados previos | Spearman de 0.450 con la proporción; el 63 % de los juegos se autopublica | 6 |
| Objetivo | `y_` | proporción, Wilson, percentil de cohorte, bueno, número de reseñas | §7.3 | 5 |

### 7.5.1 Codificación de las variables categóricas

Las variables con múltiples valores (géneros, categorías) se codifican con indicadores binarios («multi-hot»), de modo que un juego puede tener varios a la vez. Los géneros se normalizan (variantes traducidas) y las etiquetas de marketing (Indie, Early Access y Free To Play) se separan del género real, porque describen la estrategia comercial, no el tipo de juego (D-005). Aunque hay 33 géneros distintos tras normalizar, no son 33 columnas: el bloque de géneros tiene 15 (9 géneros de juego de `config.GENEROS_JUEGO`, 3 etiquetas de marketing, aviso maduro, número de géneros y sin dato). Se conservan solo las categorías presentes en al menos el 1 % de los juegos, decididas con el universo completo y no juego por juego; las menos frecuentes se resumen en un conteo. No se codifican los nombres de desarrollador ni de publisher (94,211 y 79,912 valores distintos, casi todos con un solo juego): se derivan variables de su historial (D-006, D-009).

### 7.5.2 Transformaciones

Las variables muy asimétricas se transforman en lugar de recortarse: el precio y los logros se usan en escala logarítmica, y el precio también como percentil dentro del año de lanzamiento. `precio_pct_cohorte` se calcula con los juegos del mismo año que están presentes en la tabla de entrada; los juegos gratis reciben el rango promedio de sus empates (alrededor de 0.11 en el universo limpio y 0.08 en la muestra). Como las variables se construyen antes de la partición, el percentil usa precios de juegos del mismo año que pueden quedar en otro conjunto; no usa el objetivo. El mes se representa con su seno y coseno, para respetar su carácter cíclico. Dos variables (el logaritmo del precio y su percentil por cohorte) tienen correlación de 0.98; se documentan para elegir una en el modelado. Tampoco se usan las descripciones ni las etiquetas de usuarios: el procesamiento de texto queda fuera del alcance (D-007) y las etiquetas se generan después del lanzamiento.

### 7.5.3 Escalamiento

Las variables no se escalan al construir la tabla de modelado. La estandarización se aplica solo dentro de un `Pipeline` y únicamente en los modelos sensibles a la escala (regresión regularizada), ajustada con el conjunto de entrenamiento para no introducir fuga de información; los modelos basados en árboles no la requieren.

### 7.5.4 Variables con reserva (Pre\*)

Ocho columnas de la fuente (precio, categorías, idiomas, idiomas con audio, número de DLC, logros, sitio web y correo de soporte) guardan el valor actual de la tienda y no el del lanzamiento. Si los juegos exitosos reciben después traducciones, contenido o una página de soporte, la señal podría ser consecuencia del éxito y no su causa. Por eso entran con reserva (D-010 y D-027): se audita su deriva por año (S1-09) y en el Sprint 2 se hará una ablación que compare el desempeño con y sin ellas.

---

## 7.6 Control de fuga de información

La fuga ocurre cuando el modelo usa información que no estaría disponible al predecir (Kaufman et al., 2012). Se aplicaron cinco reglas, verificadas con pruebas automáticas:

1. **Solo información previa al lanzamiento.** Las 11 columnas posteriores (reseñas, propietarios estimados, jugadores simultáneos, tiempos de juego, puntuaciones de crítica y de usuarios) se excluyen como predictoras. La auditoría de fuga muestra por qué: `user_score` correlaciona 0.997 con la proporción, pero existe en el 0.2 % de los juegos; `metacritic_score` correlaciona 0.58 con apenas el 13.8 % de cobertura.
2. **Ni el año ni la antigüedad son variables** (D-013). Se usan para filtrar, formar cohortes y particionar.
3. **Historial de desarrollador y publisher solo con el pasado y con madurez.** Para un juego lanzado en la fecha $F$ solo cuentan los juegos lanzados al menos 12 meses antes de $F$ (D-011), porque las reseñas de un juego reciente siguen acumulándose, y la calidad se promedia solo entre los que tienen al menos 50 reseñas. Nunca se usa el valor del propio juego ni el de juegos posteriores. La regla baja la correlación (de 0.54 a 0.47) y la cobertura (del 42.1 % al 32.5 %): es el costo de evitar la fuga. Queda una reserva, descrita en §7.9: la proporción positiva de cada juego anterior usa las reseñas acumuladas hasta la descarga.
4. **Percentiles de cohorte dentro del propio año** de lanzamiento, sin usar años posteriores.
5. **Partición temporal** (§7.7), para que el conjunto de prueba sea posterior al de entrenamiento.

---

## 7.7 Partición temporal

La proporción media de reseñas positivas sube año con año (0.712 en 2014; 0.834 en 2024). Una partición aleatoria mezclaría épocas y sobreestimaría el desempeño, porque el modelo vería juegos «del futuro» al entrenar; con series que cambian en el tiempo, evaluar sobre el bloque más reciente, fuera de la muestra de entrenamiento, es la opción más segura (Bergmeir y Benítez, 2012). Se adoptó una partición temporal 70/15/15 por fecha de lanzamiento (decisión 0003), aplicada sobre la muestra de §7.4.

Los cortes se calculan con los cuantiles de la fecha de lanzamiento al 70 % y al 85 %; los juegos con la fecha del corte quedan en el conjunto anterior y, como todos los juegos de un mismo día van al mismo conjunto, nunca se parte un día. La asignación no usa aleatoriedad ni ninguna columna distinta de la fecha.

**Tabla 7.4. Partición temporal de la muestra.**

| Conjunto | Juegos | Desde | Hasta | Media de `y_pct_pos` |
|---|---:|---|---|---:|
| Entrenamiento | 20,098 | 1997-06-30 | 2021-11-01 | 0.764 |
| Validación | 4,311 | 2021-11-02 | 2023-08-02 | 0.815 |
| Prueba | 4,299 | 2023-08-03 | 2024-12-31 | 0.831 |

*Fuente: `reports/metrics/03_particion_cortes.csv` y `reports/metrics/03_reporte_particion_media.csv`; fechas de corte de `evaluacion.fechasDeCorte` y decisión 0003.*

La Tabla 7.4 muestra el efecto de la deriva: la media de la proporción es 0.067 mayor en prueba que en entrenamiento. Como referencia mínima, predecir la media del entrenamiento en el conjunto de prueba da una raíz del error cuadrático medio de 0.150 con un sesgo de +0.067 (la desviación del conjunto de prueba es 0.135); todo modelo debe superarla y el sesgo debe reportarse. La «tasa base de la cohorte» se evalúa con la media del año anterior, no con la del propio año, porque en el momento de predecir esta última no se conoce. Además, en el Sprint 2 se evaluará una partición agrupada por desarrollador como prueba de robustez.

![Figura 7.5. Partición temporal](../reports/figures/03_reporte_fig7_5_particion.png)

*Figura 7.5. Partición temporal de la muestra. Arriba, juegos por año de lanzamiento según el conjunto al que pertenecen; abajo, media anual de la proporción de reseñas positivas. Las líneas punteadas marcan los cortes. Desde 2014 la media sube con los años, por lo que el conjunto de prueba tiene una recepción promedio mayor que el de entrenamiento.*

---

## 7.8 Ensamblado de la tabla de modelado

La tabla de modelado se arma uniendo los nueve bloques de columnas por `app_id` con la tabla base (`app_id`, `name`, `release_date`): 149,384 juegos × 103 columnas (3 de identificación, 95 predictoras y 5 del objetivo). Si dos bloques repiten una columna, el ensamblado falla. Tras aplicar el filtro de la muestra y la partición temporal, `data/processed/steam_modelo.parquet` queda con 28,708 juegos × 103 columnas y `data/processed/particion.parquet` asigna cada juego a entrenamiento, validación o prueba (20,098 / 4,311 / 4,299). Ambos se generan con `python -m steam_exito.pipeline`, que falla si algún paso queda pendiente.

Entre las predictoras, las columnas con más faltantes en la muestra son `dev_pct_pos_previo` (67.5 %), `pub_pct_pos_previo` (53.9 %) e `idi_n_audio` (31.4 %); en estas dos primeras el faltante significa «sin historial» y coincide con los indicadores `dev_sin_historial` y `pub_sin_historial`. Las columnas de precio tienen 2.0 % de faltantes (juegos retirados de la venta) y el resto de los bloques no tiene ninguno.

Con la proporción positiva previa del desarrollador y del publisher, la correlación de Spearman con `y_pct_pos` es de 0.474 y 0.450; ninguna otra columna supera |ρ| = 0.2 con la diferencia respecto de la cohorte (las siguientes son `ficha_n_plataformas`, 0.180, `cat_steam_cloud`, 0.178, y la plataforma Mac, 0.165). Hay 20 pares de columnas con |ρ| ≥ 0.8, entre ellos el trío de precio (0.96 a 0.98), `pub_n_previos` con `pub_n_publicados_previos` (0.9998), los conteos de juegos maduros con sus indicadores de «sin historial» y Mac con el número de plataformas (0.94). Esa redundancia se tendrá en cuenta al elegir variables en el modelado.

*Fuentes: `reports/metrics/04_ingenieria_columnas.csv`, `04_ingenieria_correlaciones.csv`, `04_ingenieria_historial.csv` y `04_ingenieria_pares_redundantes.csv`.*

---

## 7.9 Limitaciones

- **Sesgo de selección.** La muestra incluye únicamente juegos con al menos 50 reseñas y lanzados hasta 2024; los resultados no se generalizan al catálogo completo ni a lanzamientos de 2025 en adelante.
- **Variables Pre\*.** Reflejan el valor de la tienda al 24 de noviembre de 2026, no el del lanzamiento; la ablación del Sprint 2 evaluará su efecto.
- **Cobertura del historial.** Solo alrededor de un tercio de los juegos tiene historial calificado de desarrollador; los demás (*cold start*) se representan con un indicador.
- **Historial acumulado.** Aunque solo cuentan los juegos anteriores con al menos 12 meses de antigüedad, la proporción de positivas de cada uno se calcula con las reseñas acumuladas hasta la fecha de la base congelada, no con las que tenía en ese momento (D-011). La ablación del Sprint 2 (S2-06) evaluará el efecto.
- **Ceros sospechosos.** Entre el 23 % y el 38 % de los juegos de 2021 a 2024 no tiene reseñas; puede deberse a falta de exposición o a datos de SteamSpy sin actualizar, y está pendiente auditarlo contra la tienda.
- **Duplicados de contenido.** Se conservan todas las fichas con el mismo nombre, fecha y desarrollador, porque cada una tiene reseñas propias (D-035).
- **Sensibilidad de la partición.** Los cortes dependen de los cuantiles de fecha y se desplazan unos días con cualquier cambio de la muestra; se recalculan automáticamente, pero las cifras de §7.7 cambian si se modifican el umbral o el periodo.
- **Datos observacionales.** Los resultados son asociaciones, no efectos causales; no hay datos de seguidores, listas de deseos, presupuesto de marketing ni búsquedas previas, que la literatura señala como predictores importantes.

---

## Referencias

- Bergmeir, C. y Benítez, J. M. (2012). On the use of cross-validation for time series predictor evaluation. *Information Sciences*, 191, 192-213. https://doi.org/10.1016/j.ins.2011.12.028
- Kaufman, S., Rosset, S., Perlich, C. y Stitelman, O. (2012). Leakage in data mining: formulation, detection, and avoidance. *ACM Transactions on Knowledge Discovery from Data*, 6(4), art. 15. https://doi.org/10.1145/2382577.2382579
- Wilson, E. B. (1927). Probable inference, the law of succession, and statistical inference. *Journal of the American Statistical Association*, 22(158), 209-212. https://doi.org/10.1080/01621459.1927.10502953
- Sidorowicz, H. (s. f.). *Steam Games Dataset – All Games* [conjunto de datos]. Kaggle. https://www.kaggle.com/datasets/hubertsidorowicz/steam-games-dataset-daily-updates (versión congelada del 24 de noviembre de 2026; licencia MIT).

---

## Pendientes para completar el borrador (no forma parte del reporte)

| # | Pendiente | Depende de | Sección |
|---|---|---|---|
| 1 | Verificar el formato de las referencias | Lineamientos del curso | Referencias |
| 2 | Que Diana y cada responsable validen las filas de la Tabla 7.3 y las limitaciones | Revisión del PR | §7.5 y §7.9 |
