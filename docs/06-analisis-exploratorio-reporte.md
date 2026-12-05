# 6. Análisis exploratorio de datos

*Fuente principal: EDA unificado, datos congelados del 24 de noviembre de 2026. Las cifras del pipeline definitivo deben reconciliarse con las salidas del reporte antes de su entrega final.*

## 6.1 Fuente de información y alcance

El análisis exploratorio de datos (EDA) examina la calidad, distribución y relaciones de las variables disponibles para estudiar qué características de los videojuegos, observables antes de su lanzamiento, se asocian con una mayor proporción de reseñas positivas en Steam. El conjunto de referencia es Steam Games Dataset – All Games, de Hubert Sidorowicz, basado en información de Steam Store y SteamSpy. Se utilizó la versión congelada el 24 de noviembre de 2026, con 151,023 juegos y 33 columnas, a fin de asegurar la reproducibilidad de los resultados entre integrantes del equipo.

La unidad de análisis es el videojuego, identificado mediante `app_id`, y los análisis se plantean como asociaciones descriptivas, no como efectos causales. Se distingue entre atributos disponibles antes del lanzamiento (`Pre`), atributos potencialmente modificados después de este (`Pre*`) y resultados posteriores (`Post`). Solo las características admisibles y sus derivados podrán usarse como predictores; las variables `Post` se reservan para definir el objetivo o para auditorías.

## 6.2 Calidad, faltantes y consistencia de los datos

La ausencia de información no se limita a celdas nulas, debido a que también puede aparecer como cadenas vacías, listas sin elementos y ceros que en determinadas columnas representan la falta de una medición. Esta distinción es relevante porque tomar estos ceros como valores reales altera las estadísticas descriptivas y puede producir relaciones espurias.

Los faltantes son especialmente frecuentes en variables posteriores al lanzamiento. En el archivo congelado, `user_score` carece de información útil en aproximadamente el 99.9 % de los registros y `metacritic_score` en cerca del 97 %. Los tiempos de juego muestran ausencias entre 94 % y 99 %, mientras que `peak_ccu` y `recommendations` presentan alrededor de 87 % y 85 %, respectivamente. Estas limitaciones refuerzan su exclusión como predictores.

En la depuración prevista se descartan 82 registros con fecha de lanzamiento inválida, dos precios imposibles de 107,500 USD y 1,555 registros correspondientes a software o video en lugar de videojuegos. El universo limpio queda en 149,384 juegos. Tras limitar los lanzamientos hasta 2024 se obtienen 95,904 y, con el umbral de al menos 50 reseñas, la muestra acordada para el modelado es de 28,708 títulos.

También se identificaron estructuras mixtas en géneros y categorías, pues algunos registros almacenan listas de texto y otros objetos con descripciones. La diferencia global de recepción entre formatos prácticamente desaparece al contrastar juegos dentro del mismo año de lanzamiento, por lo que se trata como un artefacto del proceso de recolección y no como una variable predictora.

![Figura 1. Análisis exploratorio de Steam](../reports/figures/02_eda_01_faltantes.png)

*Figura 1. Faltantes y valores sin información. La alta ausencia en variables de actividad y puntuación refleja tanto disponibilidad desigual como información posterior al lanzamiento.*

![Figura 2. Análisis exploratorio de Steam](../reports/figures/02_eda_02_formato_mixto.png)

*Figura 2. Formatos mixtos en columnas de listas. La diferencia global entre formatos se reduce al controlar por año; se interpreta como un artefacto de captura.*

## 6.3 Variable objetivo y selección de la muestra

La respuesta principal es la proporción de reseñas positivas, definida como `positive` dividido entre la suma de `positive` y `negative`. Cuando un juego no tiene reseñas, esta proporción permanece indefinida (NaN) y no se interpreta como cero, pues no disponer de evidencia de recepción no equivale a recibir una valoración desfavorable.

Para evitar estimaciones demasiado inestables se examinó la sensibilidad al número mínimo de reseñas. Con al menos una reseña, la desviación estándar de la proporción es aproximadamente 0.238, frente a 0.180 con diez reseñas, 0.162 con treinta, 0.156 con cincuenta y 0.148 con cien. El umbral de 50 conserva alrededor del 29.9 % del universo hasta 2024, a cambio de una reducción notable de la variabilidad asociada con recuentos muy pequeños. El análisis principal utiliza ese umbral y contempla sensibilidad a 30 y 100 reseñas.

La proporción positiva presenta una distribución asimétrica hacia la izquierda: media de 0.782, mediana de 0.817, desviación estándar de 0.156 y asimetría aproximada de −1.06. Una mayoría de juegos tiene valores relativamente altos, mientras que existe una cola de recepciones desfavorables. Por ello se recomienda presentar tanto el error absoluto medio (`MAE`) como la raíz del error cuadrático medio (`RMSE`).

El EDA también comparó objetivos alternativos. El límite inferior del intervalo de Wilson y la proporción positiva muestran una correlación de Spearman de 0.974 entre los juegos con suficientes reseñas. Se propone conservar la proporción como objetivo principal y utilizar el indicador de pertenencia al cuartil superior de recepción de la cohorte como objetivo secundario de clasificación.

![Figura 3. Análisis exploratorio de Steam](../reports/figures/02_eda_03_objetivo_umbral.png)

*Figura 3. Efecto del umbral de reseñas. El mayor umbral estabiliza la respuesta, pero reduce el número de títulos elegibles.*

![Figura 4. Análisis exploratorio de Steam](../reports/figures/02_eda_04_objetivo_variantes.png)

*Figura 4. Comparación de variantes de la variable objetivo. La proporción y Wilson muestran elevada concordancia con reseñas suficientes; el percentil agrega la comparación por cohorte.*

## 6.4 Cohortes, sesgo de selección y cambios a través del tiempo

La cantidad de videojuegos lanzados aumentó de 2,461 en 2015 a 19,748 en 2024, mientras que la fracción de títulos que alcanza 50 reseñas descendió de alrededor de 77 % a 16 %. Este contraste evidencia un sesgo de selección, debido a que los modelos describirán juegos que obtuvieron un volumen mínimo de atención y sus resultados no deberán generalizarse al catálogo completo de Steam.

La recepción también varía por año. Entre los videojuegos elegibles, la proporción positiva media pasó de aproximadamente 0.713 en la cohorte de 2014 a 0.834 en la de 2024. Esto hace inconveniente una partición aleatoria, porque mezclaría juegos de distintas épocas en entrenamiento y prueba, sobreestimando potencialmente la capacidad de generalización temporal.

Se estableció una partición cronológica orientativa de 70 % para entrenamiento, 15 % para validación y 15 % para prueba. Los cortes de referencia son el 1 de noviembre de 2021 y el 2 de agosto de 2023. En la tabla guardada del EDA hay una discrepancia de una observación respecto a la muestra acordada, que se documenta al final de esta sección. La media de recepción del conjunto de prueba supera la del entrenamiento por aproximadamente 0.067; por tanto, una predicción constante basada en la media de entrenamiento introduce un sesgo que deberá discutirse al evaluar los modelos.

![Figura 5. Análisis exploratorio de Steam](../reports/figures/02_eda_05_cohortes.png)

*Figura 5. Lanzamientos, elegibilidad y cohortes. El crecimiento del catálogo contrasta con la reducción del porcentaje de juegos que supera el umbral.*

![Figura 6. Análisis exploratorio de Steam](../reports/figures/02_eda_06_deriva.png)

*Figura 6. Deriva temporal de la recepción positiva. La recepción media difiere por año y respalda una evaluación cronológica.*

## 6.5 Precio, plataformas y características de lanzamiento

El análisis exploratorio muestra que la relación entre el precio y la recepción positiva de los videojuegos no es lineal. Al comparar juegos lanzados en un mismo año, aquellos con precios entre 5 y 20 USD presentan una recepción ligeramente superior al promedio de su cohorte, mientras que los títulos con precios de 40 USD o más muestran una recepción relativamente menor.

Sin embargo, la correlación de Spearman entre el logaritmo del precio y la diferencia de recepción respecto a la cohorte es de apenas 0.044, lo que indica una relación monotónica prácticamente nula. Esto sugiere que el precio, por sí solo, tiene una capacidad limitada para explicar la recepción positiva, aunque podría aportar información cuando se combina con otras características del videojuego. Por ello, se conservará como una variable predictora, sin interpretar las asociaciones observadas como relaciones causales.

El soporte para Mac y Linux presenta diferencias positivas de aproximadamente 0.052 y 0.053 en la recepción frente a su cohorte, respectivamente, mientras que Windows es casi universal en la muestra y aporta poco para discriminar. Estas asociaciones podrían reflejar características del estudio o el esfuerzo de desarrollo y no necesariamente efectos causales del sistema operativo. El mes de lanzamiento exhibe diferencias reducidas, con un rango próximo a 0.02.

![Figura 7. Análisis exploratorio de Steam](../reports/figures/02_eda_07_precio.png)

*Figura 7. Precio y recepción ajustada por cohorte. La relación es no lineal y de magnitud moderada a pequeña.*

![Figura 8. Análisis exploratorio de Steam](../reports/figures/02_eda_08_plataforma_mes.png)

*Figura 8. Plataformas y mes de lanzamiento. Mac y Linux muestran asociaciones positivas; el mes presenta diferencias comparativamente débiles.*

## 6.6 Géneros, categorías e idiomas

Una vez normalizadas las etiquetas, los géneros muestran relaciones heterogéneas con la recepción. Massively Multiplayer (−0.108 frente a la cohorte) y Early Access (−0.068) destacan por una recepción relativa menor entre los grupos analizados; Casual presenta una diferencia cercana a +0.010 entre géneros frecuentes. La clasificación debe distinguir el género de las etiquetas de comercialización, como Early Access o Free To Play, y admitir que un juego pertenezca a múltiples categorías.

Las categorías funcionales también contienen información. Remote Play on TV presenta una diferencia positiva de alrededor de 0.056, mientras que Online Co-op y Online PvP aparecen aproximadamente 0.041 por debajo de sus cohortes. Estas diferencias orientan el uso de indicadores binarios para categorías suficientemente frecuentes; `Steam Trading Cards` se excluye por su activación condicionada a ventas posteriores.

La cobertura lingüística se asocia débilmente con la recepción. El número de idiomas presenta una correlación de Spearman de aproximadamente 0.055 con la proporción positiva y de 0.011 con la diferencia respecto de la cohorte. El análisis exige interpretar correctamente formatos mixtos, incluidos textos HTML y marcas de doblaje. Se conservarán variables de alcance lingüístico de manera cautelosa, dado que la información registrada puede reflejar traducciones incorporadas después del lanzamiento.

![Figura 9. Análisis exploratorio de Steam](../reports/figures/02_eda_09_generos.png)

*Figura 9. Géneros y diferencias de recepción por cohorte. Las diferencias entre tipos de juego apoyan el uso de codificación multi-hot.*

![Figura 10. Análisis exploratorio de Steam](../reports/figures/02_eda_10_categorias.png)

*Figura 10. Categorías funcionales y recepción. Las funcionalidades del producto presentan relaciones heterogéneas con la recepción.*

![Figura 11. Análisis exploratorio de Steam](../reports/figures/02_eda_11_idiomas.png)

*Figura 11. Idiomas, audio y recepción. La cobertura lingüística tiene una asociación marginal una vez considerada la cohorte.*

## 6.7 Historial de desarrolladores y publishers

La experiencia previa del desarrollador es la señal individual con mayor asociación descriptiva entre las variables exploradas. Sin exigir madurez, la recepción histórica del desarrollador alcanza una correlación de Spearman de aproximadamente 0.540 con la proporción positiva del juego. Al limitar los antecedentes a títulos lanzados al menos doce meses antes y con reseñas suficientes, la correlación se reduce a 0.475 y la cobertura de historial calificado a 32.5 % de la muestra. El historial del publisher presenta una correlación cercana a 0.451 y una cobertura de 46.1 %.

La restricción de doce meses evita que títulos recientes, cuyas reseñas todavía se acumulan, se traten como antecedentes maduros. También se requiere deduplicar los juegos anteriores identificados por `app_id` para que las colaboraciones entre múltiples desarrolladores o publishers no ponderen varias veces el mismo título. Los juegos sin antecedentes deben identificarse mediante un indicador de ausencia de historial (`cold start`).

No obstante, la base congelada contiene los conteos acumulados de reseñas al momento de la extracción, no fotografías históricas del instante en que se lanzó cada nuevo título. Por ello, aunque se impide utilizar juegos futuros y se impone una ventana de madurez, persiste una limitación temporal en la medición de la calidad pasada. Será importante evaluar la estabilidad de estas características y comparar modelos con y sin historial.

![Figura 12. Análisis exploratorio de Steam](../reports/figures/02_eda_12_historial.png)

*Figura 12. Historial maduro y recepción positiva. La madurez reduce la correlación y cobertura, a cambio de mejorar la plausibilidad temporal.*

## 6.8 Auditoría de información posterior al lanzamiento

El propósito de la auditoría es evitar que la aparente capacidad predictiva dependa de información que solo se conoce después del lanzamiento. Por ejemplo, `user_score` presenta una correlación de Spearman de aproximadamente 0.997 con la proporción positiva, pero su cobertura es de apenas 0.2 % y corresponde a una medición posterior. De forma análoga, `metacritic_score` alcanza una correlación próxima a 0.58, con cobertura de 13.8 %.

Otras variables posteriores, como recomendaciones, propietarios estimados, número máximo de jugadores concurrentes y tiempos de juego, se excluyen como predictores independientemente de su correlación observada. Los conteos `positive` y `negative` solo se utilizan para construir la variable objetivo y no deben incorporarse al conjunto de características que recibe el modelo.

![Figura 13. Análisis exploratorio de Steam](../reports/figures/02_eda_13_fuga_post.png)

*Figura 13. Auditoría de variables posteriores al lanzamiento. Las correlaciones de variables Post no justifican su inclusión en un modelo para antes del lanzamiento.*

## 6.9 Auditoría de variables con disponibilidad incierta (Pre*)

El precio, ciertas categorías, idiomas, doblaje y contenido descargable pueden cambiar después de que el juego comienza a venderse. La base conserva el estado observado el 24 de noviembre de 2026, no necesariamente el que existía el día del lanzamiento. Esta diferencia puede generar sesgos si los juegos exitosos son precisamente aquellos que reciben posteriormente más traducciones, contenido o ajustes comerciales.

Por ejemplo, entre las cohortes de 2012 y 2024, el precio mediano registrado pasa de 9.99 a 3.99 USD; la proporción de juegos gratuitos, de 6.9 % a 26.1 %; el número medio de idiomas, de 4.35 a 7.06; y la proporción con sitio web, de 88.7 % a 29.5 %. Estos contrastes entre cohortes no demuestran que las fichas hayan cambiado después del lanzamiento: también pueden obedecer a transformaciones del mercado, el comportamiento de las tiendas o la composición de los títulos.

Las variables `Pre*` se mantendrán con reserva y deberán evaluarse en una ablación durante el Sprint 2, comparando el desempeño de los modelos con y sin ese grupo de características.

![Figura 14. Análisis exploratorio de Steam](../reports/figures/02_eda_14_auditoria_pre_asterisco.png)

*Figura 14. Cambios entre cohortes en variables Pre*. Las diferencias entre años señalan riesgos de interpretación, no pruebas directas de modificaciones posteriores.*

## 6.10 Relaciones entre predictores y hallazgos principales

Entre las asociaciones más relevantes se encuentra la correlación de 0.98 entre el logaritmo del precio y su percentil en la cohorte, así como la de aproximadamente 0.82 entre los historiales de desarrollador y publisher. Estas relaciones aconsejan revisar redundancia, especialmente en modelos lineales o regularizados, sin asumir que la elevada correlación exige eliminar automáticamente ambas variables.

La correlación respecto a la recepción ajustada por cohorte es más elevada para el historial calificado del desarrollador (0.43) y el del publisher (0.40); en un segundo nivel aparecen Mac (0.17), Linux (0.15) y logros (0.12). El resto de las asociaciones individuales suele ser pequeño. Esto justifica comparar familias de modelos capaces de representar relaciones no lineales y efectos conjuntos, además de establecer referencias basales transparentes.

![Figura 15. Análisis exploratorio de Steam](../reports/figures/02_eda_15_correlaciones.png)

*Figura 15. Asociación y redundancia entre predictores. El historial concentra la mayor señal exploratoria; algunas variables contienen información redundante.*

## 6.11 Limitaciones y decisiones para el modelado

El análisis se basa en una fotografía observacional de una plataforma digital y no permite establecer relaciones causales. El umbral de reseñas introduce sesgo de selección hacia títulos con mayor visibilidad; las variables `Pre*` pueden incluir información incorporada después del lanzamiento; y los historiales de recepción utilizan conteos acumulados a la fecha de extracción, aunque se restrinja la elegibilidad temporal de los antecedentes.

El EDA respalda las decisiones de utilizar la proporción positiva como objetivo principal, trabajar con un mínimo de 50 reseñas, excluir lanzamientos posteriores a 2024, realizar partición temporal y evitar todas las variables `Post`. También justifica conservar representaciones de precio, plataformas, géneros, categorías, idiomas e historiales, con controles de disponibilidad temporal y evaluaciones de sensibilidad.

### Tabla 6.1. Hallazgos e implicaciones para el modelado

| Hallazgo | Evidencia principal | Implicación |
| --- | --- | --- |
| Calidad de los datos | Nulos, ceros y listas vacías representan mecanismos distintos | Normalizar tipos y tratar ausencias por variable |
| Selección de muestra | La desviación baja de 0.238 (≥1) a 0.156 (≥50) | Usar ≥50; sensibilidad con 30 y 100 |
| Temporalidad | Media de 0.713 (2014) a 0.834 (2024) | Partición cronológica 70/15/15 |
| Precio y plataformas | Efecto no lineal de precio; Mac/Linux ~+0.05 | Mantener efectos flexibles y evitar causalidad |
| Géneros y categorías | Variación por etiquetas y funcionalidades | Codificación multi-hot, exclusión de Trading Cards |
| Idiomas | Asociación débil después de ajustar por cohorte | Conservar con reserva Pre* |
| Historial | Dev Spearman ~0.475; pub ~0.451 con madurez | Ventana de 12 meses, deduplicación y cold start |
| Fuga | Variables Post altamente asociadas al objetivo | Excluir del conjunto predictor |
| Pre* | Valor observado en 2026 puede diferir del de lanzamiento | Ablación con/sin Pre* |
