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

Fuente: `reports/metrics/05_decision_grupos.csv`. Categorías presenta el mayor deterioro individual. Fecha y ficha se recomiendan retirar; los seis grupos restantes se conservan. Fecha, ficha y desarrollador están cerca del umbral, por lo que la recomendación es una aplicación de la regla operativa y no una prueba de significancia. Queda pendiente S2-06 y la integración de `GRUPOS_FINALES` por Filiberto. No se utilizó prueba.
