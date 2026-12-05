
---
titulo: Exploración de modelos
estado: borrador
notebook: notebooks/06a_baselines.ipynb
---

# Exploración de modelos

## Partición de evaluación

El objetivo de esta etapa es establecer un marco de evaluación común que permita comparar el desempeño de los distintos modelos de aprendizaje de máquina bajo condiciones metodológicas equivalentes.

Se utiliza la muestra definida durante el Sprint 1, que considera videojuegos lanzados hasta 2024, sin establecer un año mínimo de lanzamiento y con al menos 50 reseñas.

La muestra final está conformada por 28,708 videojuegos y 95 variables predictoras, organizadas en ocho grupos:

- Precio.
- Fecha de lanzamiento.
- Características de la ficha del videojuego.
- Géneros.
- Categorías.
- Idiomas.
- Historial del desarrollador.
- Historial del publisher.

Fuente: [04_ingenieria_bloques.csv](../reports/metrics/04_ingenieria_bloques.csv). Se excluyen las cinco columnas correspondientes al bloque objetivo.

### Partición temporal

De acuerdo con la decisión D-020, se utiliza una partición temporal basada en la fecha de lanzamiento de los videojuegos, con proporciones nominales de 70% para entrenamiento, 15% para validación y 15% para prueba.

A diferencia de una partición aleatoria, la separación temporal permite evaluar la capacidad de los modelos para generalizar hacia videojuegos lanzados en periodos posteriores a los utilizados durante el entrenamiento, aproximándose al escenario de aplicación del proyecto.

**Tabla 7.1. Distribución de la muestra por conjunto.**

| Conjunto | Número de juegos | Proporción |
|---|---:|---:|
| Entrenamiento | 20,098 | 70.01% |
| Validación | 4,311 | 15.02% |
| Prueba | 4,299 | 14.97% |
| Total | 28,708 | 100.00% |

Fuente: [03_limpieza_particion.csv](../reports/metrics/03_limpieza_particion.csv) y [03_particion_cortes.csv](../reports/metrics/03_particion_cortes.csv).

Durante la exploración de modelos se utilizan exclusivamente los conjuntos de entrenamiento y validación, equivalentes a 24,409 observaciones.

El conjunto de entrenamiento contiene videojuegos lanzados hasta el 1 de noviembre de 2021, mientras que el conjunto de validación comprende los lanzamientos del 2 de noviembre de 2021 al 2 de agosto de 2023.

El conjunto de prueba permanece reservado para la evaluación final de S2-07 y las actividades de interpretación autorizadas en S2-08.

### Validación cruzada temporal

Para el ajuste de hiperparámetros de los modelos posteriores se establece un esquema de validación cruzada temporal mediante `TimeSeriesSplit`, con cinco divisiones y exclusivamente dentro del conjunto de entrenamiento.

Este procedimiento, conocido como forward chaining, utiliza ventanas de entrenamiento crecientes y evalúa cada modelo sobre observaciones ubicadas posteriormente en el orden cronológico de los datos.

La función `cvTemporal()` centraliza este procedimiento, de manera que los modelos posteriores utilicen un criterio de validación consistente.

A diferencia de la partición principal, los folds de validación cruzada se construyen por posición sobre las observaciones ordenadas cronológicamente. Por ello, videojuegos lanzados en una misma fecha podrían quedar en los conjuntos de entrenamiento y validación de un mismo fold, aunque ninguna observación de entrenamiento tendrá una fecha posterior a las observaciones de validación del fold correspondiente.

Los modelos base de esta sección no requieren búsqueda de hiperparámetros.

### Prevención de fuga de información

La preparación de los datos se realiza mediante el módulo `datos_modelo.py`, que centraliza la carga de la tabla de modelado, la partición temporal y la selección de variables predictoras.

Se establecen las siguientes medidas para prevenir la fuga de información:

- Exclusión de las observaciones de prueba del objeto de modelado mediante `incluirPrueba=False`.
- Selección de variables predictoras mediante los prefijos definidos en `config.GRUPOS_VARIABLES`.
- Exclusión de identificadores, nombres, fechas originales, variables objetivo y variables posteriores al lanzamiento.
- Ajuste de las transformaciones de preprocesamiento de los modelos exclusivamente con los datos de entrenamiento.
- Construcción de las referencias históricas de los baselines utilizando únicamente información de conjuntos anteriores al evaluado.

Adicionalmente, se incorpora una prueba de arquitectura que verifica el uso restringido del argumento explícito `incluirPrueba=True` dentro de los módulos y scripts del proyecto.

Las variables identificadas como Pre* se conservan inicialmente bajo las reservas metodológicas establecidas por el equipo. Su contribución y sensibilidad se analizarán posteriormente mediante los ejercicios de ablación.

Estas medidas buscan reducir el riesgo de obtener estimaciones artificialmente optimistas del desempeño predictivo.

## Métricas

Las métricas de evaluación se centralizan en el módulo `metricas.py`, con el propósito de garantizar que todos los modelos del proyecto sean comparados utilizando las mismas definiciones y criterios.

### Métricas de regresión

La variable objetivo principal es `y_pct_pos`, correspondiente a la proporción de reseñas positivas de cada videojuego.

Se consideran tres métricas de evaluación.

#### Raíz del error cuadrático medio (RMSE)

$$
RMSE = \sqrt{\frac{1}{n}\sum_{i=1}^{n}(y_i-\hat{y}_i)^2}
$$

El RMSE mide la magnitud del error predictivo y penaliza en mayor medida los errores grandes debido al término cuadrático.

Esta será la métrica principal para comparar el desempeño predictivo de los modelos de regresión. Valores menores indican un mejor desempeño.

#### Error absoluto medio (MAE)

$$
MAE = \frac{1}{n}\sum_{i=1}^{n}|y_i-\hat{y}_i|
$$

El MAE representa la magnitud promedio de los errores absolutos de predicción y proporciona una medida complementaria al RMSE, menos sensible a errores extremos.

#### Sesgo

$$
Sesgo = \frac{1}{n}\sum_{i=1}^{n}(y_i-\hat{y}_i)
$$

El sesgo se define como el promedio de los residuos, conservando la convención de signo utilizada en el curso.

Su interpretación es la siguiente:

- Sesgo positivo: el modelo subestima, en promedio, la variable objetivo.
- Sesgo negativo: el modelo sobreestima, en promedio, la variable objetivo.
- Sesgo cercano a cero: no se observa una desviación promedio importante entre las predicciones y los valores reales.

Un sesgo cercano a cero no implica necesariamente un menor error predictivo, debido a que los errores positivos y negativos pueden compensarse entre sí.

### Métricas de clasificación

Para el objetivo binario `y_bueno`, se utilizan las siguientes métricas.

#### Área bajo la curva ROC (AUC-ROC)

El AUC-ROC mide la capacidad del modelo para discriminar entre las clases positiva y negativa, considerando distintos umbrales de clasificación.

Un AUC de 0.5 representa una capacidad discriminatoria equivalente a una referencia aleatoria, mientras que valores cercanos a 1 indican una mayor capacidad de discriminación.

#### Precisión

$$
Precision = \frac{TP}{TP+FP}
$$

Representa la proporción de observaciones clasificadas como positivas que efectivamente pertenecen a la clase positiva.

#### Sensibilidad (Recall)

$$
Recall = \frac{TP}{TP+FN}
$$

Representa la proporción de observaciones positivas que son identificadas correctamente por el modelo.

#### Prevalencia

$$
Prevalencia = \frac{TP+FN}{n}
$$

Corresponde a la proporción de observaciones que pertenecen a la clase positiva dentro del conjunto evaluado.

Esta medida proporciona una referencia para interpretar el desempeño de los clasificadores, particularmente cuando existe desbalance entre las clases.

En las expresiones anteriores, TP representa los verdaderos positivos, FP los falsos positivos, FN los falsos negativos y n el número total de observaciones.

### Selección del umbral de clasificación

El umbral de clasificación se selecciona maximizando la métrica F1 sobre el conjunto de validación.

$$
F1 = 2\frac{Precision \cdot Recall}{Precision+Recall}
$$

La función `umbralF1()` centraliza este procedimiento.

Una vez seleccionado el umbral, se mantiene fijo para calcular las métricas de entrenamiento cuando existen predicciones disponibles.

Las métricas de precisión y sensibilidad obtenidas en validación están condicionadas a esta selección del umbral. La evaluación sobre un conjunto independiente se realizará durante la etapa final del proyecto.

## Modelos base

Los modelos base, o baselines, constituyen referencias de desempeño que permiten determinar si el incremento en complejidad de los modelos posteriores se traduce en una mejora efectiva de su capacidad predictiva.

Se consideran tres modelos base de regresión y dos referencias de clasificación.

### Modelos base de regresión

#### B1. Media del conjunto de entrenamiento

El primer modelo asigna a todos los videojuegos la media de la variable objetivo observada en el conjunto de entrenamiento.

$$
\hat{y}_i = \bar{y}_{train}
$$

Este modelo no utiliza las características individuales de los videojuegos, por lo que representa una referencia mínima de desempeño.

Su implementación se realiza mediante la función `baselineMediaTrain()`.

#### B2. Media de la cohorte previa

El segundo modelo incorpora información temporal mediante la media de la proporción de reseñas positivas correspondiente a una cohorte anterior.

Para un videojuego lanzado en el año Y, se utiliza la media de los videojuegos lanzados en el año Y-1 que pertenecen a conjuntos anteriores al conjunto evaluado.

Cuando no existe información disponible para el año anterior, se utiliza la cohorte previa más reciente que se encuentre disponible.

Para evaluar el conjunto de validación, la referencia se construye exclusivamente con observaciones de entrenamiento.

Este procedimiento busca capturar parcialmente los cambios temporales en la proporción de reseñas positivas, sin utilizar los valores de la variable objetivo del conjunto que se está evaluando.

No se reportan métricas de entrenamiento para este baseline, debido a que no existe un conjunto anterior a train dentro del esquema de evaluación definido.

Su implementación se realiza mediante la función `baselineCohortePrevia()`.

#### B3. Regresión lineal por mínimos cuadrados ordinarios (OLS)

El tercer modelo consiste en una regresión lineal múltiple sin regularización que utiliza como entrada las 95 variables predictoras disponibles.

$$
\hat{y}_i = \hat{\beta}_0 +
\sum_{j=1}^{p}\hat{\beta}_j x_{ij}
$$

Donde p representa el número de variables resultantes del preprocesamiento, incluyendo los indicadores de valores faltantes incorporados durante la imputación.

El modelo se implementa mediante un Pipeline de scikit-learn compuesto por:

- Imputación de valores faltantes mediante la mediana, incorporando indicadores de ausencia.
- Estandarización de las variables predictoras.
- Regresión lineal por mínimos cuadrados ordinarios.

Todos los componentes del Pipeline se ajustan exclusivamente con el conjunto de entrenamiento.

Posteriormente, las transformaciones y el modelo ajustado se aplican al conjunto de validación.

La regresión lineal proporciona una referencia que incorpora las características individuales de los videojuegos, permitiendo evaluar posteriormente el beneficio de utilizar regularización, relaciones no lineales e interacciones entre variables.

Una limitación de OLS es que sus predicciones no están restringidas al intervalo [0,1], a pesar de que la variable objetivo representa una proporción. Para conservar una referencia lineal sin modificaciones adicionales, las métricas se calculan utilizando las predicciones originales del modelo.

Su implementación se realiza mediante la función `baselineOLS()`.

### Resultados de regresión

**Tabla 7.2. Desempeño de los modelos base de regresión.**

| Modelo | Conjunto | RMSE | MAE | Sesgo |
|---|---|---:|---:|---:|
| B1 - Media de train | Train | 0.160377 | 0.128228 | 0.000000 |
| B1 - Media de train | Valid | 0.145354 | 0.122433 | +0.050301 |
| B2 - Cohorte previa | Train | N/A | N/A | N/A |
| B2 - Cohorte previa | Valid | 0.136461 | 0.108944 | +0.003659 |
| B3 - OLS | Train | 0.141884 | 0.111136 | 0.000000 |
| B3 - OLS | Valid | 0.130139 | 0.104430 | +0.027666 |

Fuente: [06a_baselines.csv](../reports/metrics/06a_baselines.csv).

Los valores N/A indican métricas no aplicables bajo la metodología establecida.

Los resultados muestran que la incorporación de información temporal mediante B2 reduce el error predictivo respecto a B1, mientras que la regresión lineal obtiene el menor RMSE y MAE en validación.

**Figura 7.1. Comparación del RMSE de los modelos base en validación.**

![RMSE de los baselines](../reports/figures/06a_baselines_rmse.png)

Fuente: elaboración propia a partir de `06a_baselines.csv`.

En términos de RMSE, la regresión lineal presenta una reducción del error de aproximadamente 10.47% respecto al modelo basado en la media de entrenamiento y de 4.63% respecto al modelo de cohorte previa.

Estos resultados sugieren que las características individuales de los videojuegos aportan información predictiva adicional respecto a las referencias que únicamente utilizan medidas agregadas de la variable objetivo.

Sin embargo, esta comparación es descriptiva y no constituye por sí misma una prueba de significancia estadística de las diferencias de desempeño.

**Figura 7.2. Comparación del sesgo de los modelos base en validación.**

![Sesgo de los baselines](../reports/figures/06a_baselines_sesgo.png)

Fuente: elaboración propia a partir de `06a_baselines.csv`.

Los tres modelos presentan un sesgo positivo en validación, lo que indica que subestiman, en promedio, la proporción observada de reseñas positivas.

El modelo B1 presenta el mayor sesgo, con un valor de 0.050301, equivalente a una subestimación promedio de aproximadamente 5.03 puntos porcentuales.

Este comportamiento es consistente con la diferencia entre la media de entrenamiento y la media de validación, cuyos valores son aproximadamente 0.7644 y 0.8147, respectivamente, de acuerdo con [03_limpieza_particion.csv](../reports/metrics/03_limpieza_particion.csv).

Por su parte, B2 presenta el menor sesgo absoluto, equivalente a una subestimación promedio de aproximadamente 0.37 puntos porcentuales.

Aunque OLS obtiene el menor error predictivo, su sesgo es superior al de B2. Esto evidencia la importancia de evaluar de manera conjunta la magnitud de los errores y la dirección de las desviaciones promedio.

Asimismo, los menores valores de RMSE y MAE en validación respecto a entrenamiento para B1 y B3 no deben interpretarse automáticamente como evidencia de una mejor generalización, ya que ambos conjuntos corresponden a periodos distintos y pueden presentar diferentes distribuciones de la variable objetivo.

### Modelos base de clasificación

Para el objetivo binario `y_bueno`, se consideran dos referencias.

#### Prevalencia constante

El modelo asigna a todos los videojuegos una probabilidad de pertenecer a la clase positiva igual a la prevalencia observada en entrenamiento.

$$
\hat{p}_i = \frac{1}{n_{train}}
\sum_{j \in train} y_j
$$

En esta expresión, la variable objetivo corresponde a la etiqueta binaria `y_bueno`.

Dado que todos los videojuegos reciben la misma probabilidad, el modelo no tiene capacidad para discriminar entre las clases positiva y negativa.

#### Prevalencia de la cohorte previa

Este modelo utiliza la prevalencia observada en la cohorte anterior, siguiendo las mismas restricciones temporales establecidas para B2 en regresión.

La incorporación de información temporal permite que las probabilidades asignadas puedan variar entre cohortes, aunque no considera las características individuales de los videojuegos.

### Resultados de clasificación

**Tabla 7.3. Desempeño de los modelos base de clasificación.**

| Modelo | Conjunto | AUC | Precisión | Recall | Umbral | Prevalencia |
|---|---|---:|---:|---:|---:|---:|
| Prevalencia constante | Train | 0.500000 | 0.250075 | 1.000000 | 0.250075 | 0.250075 |
| Prevalencia constante | Valid | 0.500000 | 0.245883 | 1.000000 | 0.250075 | 0.245883 |
| Cohorte previa | Train | N/A | N/A | N/A | N/A | 0.250075 |
| Cohorte previa | Valid | 0.505265 | 0.245883 | 1.000000 | 0.247175 | 0.245883 |

Fuente: [06a_baselines_clasificacion.csv](../reports/metrics/06a_baselines_clasificacion.csv).

El modelo de prevalencia constante obtiene un AUC de 0.5, consistente con su incapacidad para discriminar entre las clases.

El modelo de cohorte previa obtiene un AUC de 0.505265 en validación, lo que representa una mejora marginal respecto a la referencia constante.

**Figura 7.3. Comparación del AUC-ROC de los modelos base en validación.**

![AUC de los baselines](../reports/figures/06a_baselines_auc.png)

Fuente: elaboración propia a partir de `06a_baselines_clasificacion.csv`.

Ambos modelos presentan una sensibilidad de 1 y una precisión de aproximadamente 0.246 en validación.

Estos resultados se explican porque, con los umbrales seleccionados, ambos modelos clasifican todos los videojuegos como pertenecientes a la clase positiva.

En consecuencia, identifican correctamente todas las observaciones positivas, pero también clasifican incorrectamente las observaciones negativas.

La precisión coincide con la prevalencia de la clase positiva del conjunto evaluado.

Este resultado demuestra que una sensibilidad elevada no implica necesariamente una buena capacidad predictiva y que resulta indispensable considerar métricas complementarias para evaluar el desempeño de los clasificadores.

### Verificación de los criterios de aceptación

Como parte de S2-01, se establecieron dos referencias numéricas para verificar la consistencia de la muestra y de los resultados obtenidos.

**Tabla 7.4. Verificación de los criterios de aceptación de S2-01.**

| Indicador | Valor esperado | Valor obtenido | Diferencia absoluta | Tolerancia | Resultado |
|---|---:|---:|---:|---:|---|
| Media de train | 0.764000 | 0.764397 | 0.000397 | 0.002 | Cumple |
| Sesgo de B1 en valid | 0.051000 | 0.050301 | 0.000699 | 0.002 | Cumple |

Fuente: [03_limpieza_particion.csv](../reports/metrics/03_limpieza_particion.csv), [06a_baselines.csv](../reports/metrics/06a_baselines.csv) y notebook [06a_baselines.ipynb](../notebooks/06a_baselines.ipynb).

La media de entrenamiento registrada en el CSV del Sprint 1 es 0.7644, consistente con el valor de 0.764397 obtenido durante S2-01 y presentado con mayor precisión decimal.

Ambos resultados se encuentran dentro de la tolerancia establecida, lo que confirma la consistencia de los indicadores evaluados respecto a las referencias metodológicas del proyecto.

### Conclusiones de los modelos base

Los resultados obtenidos permiten establecer las referencias iniciales para la comparación de los modelos de aprendizaje de máquina del Sprint 2.

En regresión, OLS proporciona la referencia de menor error predictivo en validación, con un RMSE de 0.130139 y un MAE de 0.104430.

Por otra parte, el modelo de cohorte previa constituye la referencia con menor sesgo absoluto, con un valor de 0.003659.

En clasificación, el desempeño de ambos modelos se encuentra cercano a una referencia sin capacidad discriminatoria, lo que permite establecer un punto de comparación para evaluar la utilidad de incorporar las características individuales de los videojuegos.

Las siguientes etapas analizarán si la incorporación de regularización, modelos no lineales y ajuste de hiperparámetros permite mejorar estos resultados.

Las comparaciones deberán realizarse bajo el mismo marco de evaluación y sin utilizar el conjunto de prueba para seleccionar los modelos.

### Reproducibilidad

Los resultados de los baselines de esta sección se generan mediante el siguiente comando, ejecutado desde la raíz del repositorio:

```bash
python scripts/s2_01_baselines.py
```

El script utiliza los módulos compartidos del proyecto y la configuración centralizada en `config.py`.

Los archivos generados son:

- `reports/metrics/06a_baselines.csv`
- `reports/metrics/06a_baselines_clasificacion.csv`
- `reports/figures/06a_baselines_rmse.png`
- `reports/figures/06a_baselines_sesgo.png`
- `reports/figures/06a_baselines_auc.png`

La presentación e interpretación de los resultados se encuentra en el notebook [06a_baselines.ipynb](../notebooks/06a_baselines.ipynb).

## Modelos candidatos

_Pendiente._

## Ajuste de hiperparámetros

_Pendiente._

## Comparación de resultados

_Pendiente._
