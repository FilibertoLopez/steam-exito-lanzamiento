---
titulo: Selección de variables
estado: borrador
notebook: notebooks/05_seleccion_variables.ipynb
---

# Selección de variables

## Criterio: disponible antes del lanzamiento

La selección parte de los grupos definidos en `config.GRUPOS_VARIABLES`. No se incluyen identificadores, variables POST, año ni antigüedad como predictores. Las variables Pre* se consideran con reserva debido a que reflejan la ficha actual de Steam y no necesariamente su estado al lanzamiento. D-027 incluye precio, categorías, idiomas y las variables de logros, sitio web y correo de soporte.

## Control de fuga de información

Se ajusta cada escenario con entrenamiento y se calcula su desempeño en validación, manteniendo la familia e hiperparámetros del candidato de S2-04. El conjunto de prueba permanece excluido (D-024). Para la diferencia de RMSE se utiliza bootstrap pareado por desarrollador (D-026). La comparación por año permite examinar si la utilidad de Pre* es mayor para juegos antiguos; tal patrón sería compatible con acumulación posterior, sin establecer causalidad.

## Colinealidad y métodos de selección

Eliminar o conservar un bloque mide su contribución predictiva condicional al resto de variables, no su efecto causal. Los bloques pueden contener información redundante; por ello, las ablaciones individuales no garantizan que eliminar simultáneamente todos los grupos recomendados conserve el desempeño.

**Tabla 6.1.** Ablaciones por grupo (`reports/metrics/05_ablacion_grupos.csv`). Incluye RMSE, MAE, sesgo, diferencia de RMSE y error estándar. **Figura 6.1.** Diferencias al retirar cada grupo (`reports/figures/05_ablacion_grupos.png`).

**Tabla 6.2.** Sensibilidad Pre* por año (`reports/metrics/05_ablacion_pre_asterisco_por_anio.csv`). La comparación usa predicciones del mismo ajuste global, desglosadas por cohorte de validación.

## Conjunto final

D-026 elimina un grupo si el incremento de RMSE al retirarlo es menor o igual a un error estándar de la diferencia pareada. La recomendación se registra en `05_decision_grupos.csv` para que el dueño de `config.py` fije `GRUPOS_FINALES`. Si retirar Pre* resulta conveniente, se consulta al equipo porque parte de Pre* corresponde a columnas sueltas de ficha (D-027).

## Resultados de S2-05

En validación (4,311 juegos), `candidato-v1` reproduce el RMSE de S2-04: 0.124297. Las diferencias se estiman con bootstrap pareado por desarrollador.

| Escenario | RMSE | MAE | Sesgo |
| --- | ---: | ---: | ---: |
| Completo | 0.124297 | 0.096733 | 0.013067 |
| Sin Pre* | 0.137235 | 0.110752 | 0.039896 |
| Solo Pre* | 0.129390 | 0.101900 | 0.010569 |

Fuente: `reports/metrics/05_ablacion_grupos.csv`. Al retirar Pre*, el RMSE aumenta 10.41 % y se incrementa la subestimación. La utilidad predictiva de estos atributos no garantiza su disponibilidad al lanzamiento.

En la Tabla 6.2, el ΔRMSE al retirar Pre* es 0.013494 (2021; n=405), 0.013275 (2022; n=2,408) y 0.012250 (2023; n=1,498). El patrón es compatible con acumulación posterior, pero las diferencias entre cohortes son pequeñas frente a sus errores estándar y no se ha contrastado formalmente la tendencia.

**Tabla 6.3.** Recomendación por grupo (D-026).

| Grupo | ΔRMSE | EE | Decisión |
| --- | ---: | ---: | --- |
| precio | 0.001741 | 0.000348 | se queda |
| fecha | 0.000260 | 0.000264 | se va |
| ficha | 0.000538 | 0.000542 | se va |
| generos | 0.001440 | 0.000740 | se queda |
| categorias | 0.002267 | 0.000618 | se queda |
| idiomas | 0.001638 | 0.000633 | se queda |
| desarrollador | 0.000373 | 0.000356 | se queda |
| publisher | 0.000689 | 0.000420 | se queda |

Fuente: `reports/metrics/05_decision_grupos.csv`. Categorías presenta el mayor deterioro individual. Fecha y ficha se recomiendan retirar; los seis grupos restantes se conservan. Fecha, ficha y desarrollador están cerca del umbral, por lo que la recomendación es una aplicación de la regla operativa y no una prueba de significancia. La recomendación se complementa con S2-06; queda pendiente la integración de `GRUPOS_FINALES` por Filiberto. No se utilizó prueba.


## Resultados de S2-06

**Tabla 6.4.** Ablación del historial en validación.

| Escenario | RMSE | MAE | Sesgo | ΔRMSE | EE |
| --- | ---: | ---: | ---: | ---: | ---: |
| Completo | 0.124297 | 0.096733 | 0.013067 | 0 | 0 |
| Sin desarrollador | 0.124670 | 0.097401 | 0.012976 | 0.000373 | 0.000356 |
| Sin publisher | 0.124986 | 0.097163 | 0.013261 | 0.000689 | 0.000420 |
| Sin ambos | 0.126942 | 0.100000 | 0.017007 | 0.002645 | 0.000661 |

Fuente: `reports/metrics/05_ablacion_historial.csv`. **Figura 6.2.** ΔRMSE al retirar el historial (±1 EE), `reports/figures/05_ablacion_historial.png`. Retirar ambos bloques eleva el RMSE 2.13 %, más que retirar cada bloque por separado. El resultado es compatible con redundancia parcial entre ambos historiales y respalda su utilidad predictiva.

**Tabla 6.5.** RMSE global fuera de fold (train ∪ validación; 24,409 juegos).

| Escenario | CV aleatoria | CV agrupada | Brecha |
| --- | ---: | ---: | ---: |
| Completo | 0.133191 | 0.134927 | 0.001736 |
| Sin ambos | 0.136875 | 0.138568 | 0.001693 |

Fuente: `reports/metrics/05_agrupada_vs_aleatoria.csv`. Se utilizan cinco folds. Las brechas similares muestran que no puede atribuirse todo el deterioro a memorización del historial. La utilidad predictiva del historial se mantiene al agrupar por desarrollador. Esta CV mezcla épocas y no reconstruye el historial dentro de cada fold, por lo que no sustituye la validación temporal ni elimina el riesgo de fuga.

**Tabla 6.6.** RMSE por disponibilidad de historial del desarrollador en validación.

| Escenario | Sin historial (n=2,648) | Con historial (n=1,663) |
| --- | ---: | ---: |
| Completo | 0.130634 | 0.113478 |
| Sin desarrollador | 0.130361 | 0.115029 |
| Sin publisher | 0.131046 | 0.114679 |
| Sin ambos | 0.130192 | 0.121588 |

Fuente: `reports/metrics/05_cold_start.csv`. El 61.42 % de validación carece de historial calificado del desarrollador. Para los juegos con historial, eliminar ambos bloques aumenta el RMSE 7.15 %; para los juegos sin historial el cambio es pequeño y favorable. El sesgo del modelo completo es mayor sin historial (0.020277 frente a 0.001587). Las diferencias de composición de ambos segmentos impiden interpretar la brecha como efecto causal.

**Tabla 6.7.** Sensibilidad a la madurez del historial del desarrollador (D-011).

| Meses mínimos | RMSE | MAE | Sesgo | ΔRMSE | EE |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 12 | 0.124297 | 0.096733 | 0.013067 | 0 | 0 |
| 24 | 0.124582 | 0.097149 | 0.013861 | 0.000285 | 0.000264 |

Fuente: `reports/metrics/05_sensibilidad_madurez.csv`. Se reconstruye únicamente el bloque del desarrollador con la limpieza oficial, manteniendo fijo publisher. El incremento relativo de RMSE es 0.23 %. La sensibilidad es pequeña, pero las reseñas acumuladas hasta 2026 pueden contener información posterior al lanzamiento aun con una madurez mayor. Se requieren datos históricos fechados para descartar esa fuga.

### Recomendación de grupos tras S2-06

La Tabla 6.3 conserva las mismas decisiones tras actualizar los resultados de desarrollador y publisher en `reports/metrics/05_decision_grupos.csv`. Se recomienda mantener precio, géneros, categorías, idiomas, desarrollador y publisher, y retirar fecha y ficha. La decisión del desarrollador apenas supera un EE; D-026 es una regla de parsimonia, no una prueba formal de significancia. La evidencia respalda la utilidad del historial (H1), pero no establece que sea el grupo más fuerte. Se deja la configuración final a Filiberto (PR #86). No se utilizó el conjunto de prueba.
