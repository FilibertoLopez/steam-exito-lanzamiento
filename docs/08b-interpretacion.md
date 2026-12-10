# Interpretación del modelo (S2-08, #54)

Responsable: Luis. Revisa: Filiberto.

## Protocolo previo a la interpretación

Borrador de reglas operativas definido antes de observar las importancias y curvas de S2-08. Las hipótesis originales se conservan tal como están en `01-planteamiento.md`, §4.6, tabla 4.2. Ya se conocen las métricas globales de S2-07 y la evidencia de S2-05/S2-06; no se declara que el conjunto de prueba sea completamente desconocido.

Se utiliza el regresor congelado `models/09_modelo_final.joblib` con las columnas de `config.GRUPOS_FINALES` en el orden de entrenamiento. No se reajusta ni se seleccionan variables con la prueba. La importancia se calcula en prueba, y las curvas en validación (que participó en el reajuste final; son descriptivas). Se verifican los app_id, los objetivos y las predicciones contra `09_predicciones_prueba.csv` antes de interpretar.

La importancia es el incremento medio del RMSE de las permutaciones (`config.N_REPETICIONES_PERMUTACION`, `config.SEMILLA`). Las columnas de cada bloque se permutan juntas con el mismo orden de filas. Se reportan la desviación estándar y el IC t de Student para la media de las permutaciones (`config.NIVEL_CONFIANZA`); el IC refleja incertidumbre Monte Carlo condicional al modelo y muestra fijos, no incertidumbre poblacional. Se considera señal positiva si el límite inferior es mayor que cero, y ausencia de señal positiva si el límite superior es menor o igual a cero; en otro caso, la señal es incierta. Las comparaciones de curvas y rangos son descriptivas, no pruebas de significancia.

## Reglas de decisión propuestas para fijar antes de la corrida

Las reglas se operacionalizan con contrastes previamente especificados; no se cambian tras observar las salidas. Los valores ancla de precio e idiomas derivan del EDA y deberán parametrizarse en coordinación con el dueño de `config.py` antes de la corrida. Si faltan predictores o hay insuficiente soporte de los anclajes en validación, el contraste afectado es no concluyente.

| ID | Regla para respaldada | Regla para no respaldada | Otros casos |
|---|---|---|---|
| H1 | El bloque desarrollador tiene señal positiva, ocupa el primer lugar por ΔRMSE entre los seis bloques, y la dependencia parcial de `dev_pct_pos_previo` en juegos con historial aumenta entre sus cuartiles 25 y 75 de validación. | Otro bloque supera al desarrollador con IC de permutación separados, o la predicción decrece entre ambos cuartiles, o el bloque no muestra señal positiva (IC superior ≤ 0). | No concluyente. La ablación conjunta dev/pub y la validación agrupada de S2-06 complementan el contraste; la comparación de IC no es una prueba formal entre grupos. |
| H2 | Los subbloques de indicadores de géneros de juego y etiquetas de marketing tienen señal positiva. En validación, el contraste PDP binario (valor 1 menos valor 0) de Casual es mayor que el de Massively Multiplayer y el de Early Access es menor que el de Casual. | El bloque de géneros completo tiene IC superior ≤ 0. | No concluyente. Los contrastes elegidos ilustran diferencias concretas, no una afirmación sobre todas las etiquetas. Se incluye además la curva de `gen_n_generos`. |
| H3 | El bloque precio tiene señal positiva y las predicciones de la PDP de `precio_log` para 10 y 20 USD superan las tres predicciones para 0, 5 y 40 USD (transformación log1p). | El bloque precio tiene IC superior ≤ 0, o ambas predicciones medias son menores o iguales a todas las de los extremos. | No concluyente. Se reporta toda la curva, no solo los anclajes. |
| H4 | El bloque idiomas tiene señal positiva; en la PDP de `idi_n_idiomas`, el incremento de 1 a 6 idiomas es mayor que el de 6 a 11, y ambos son positivos. | El bloque idiomas tiene IC superior ≤ 0, o la curva presenta disminución neta entre 1 y 11, o ambos incrementos son positivos pero el segundo supera al primero. | No concluyente. |
| H5 | El bloque categorías tiene señal positiva y al menos dos de los tres contrastes PDP binarios de `cat_steam_achievements`, `cat_steam_cloud`, `cat_full_controller_support` son positivos. | El bloque categorías tiene IC superior ≤ 0, o los tres contrastes son no positivos. | No concluyente. El contraste se limita a estas funciones; `ficha_tiene_logros` está excluida y no se equipara al indicador de categoría. |
| H6 | No evaluable directamente: las tres variables de plataforma están excluidas del regresor congelado. | No evaluable directamente. | No concluyente. Se reporta la ablación del bloque ficha en validación y los coeficientes de Lasso de las variables de plataforma, sin atribuirles un ΔRMSE individual de cero. |

## Parámetros operativos de las curvas y verificación

Propuesta de configuración `config.INTERPRETACION` (pendiente del visto bueno de Filiberto). Se fijan antes de la corrida real:

- Precio: anclajes de 0, 5, 10, 20 y 40 USD, transformados con log1p. Se requiere al menos 10 juegos de validación en un entorno de ±1 USD para cada precio positivo, sin incluir los gratuitos; para cero, se cuentan los gratuitos. No se extrapolan anclajes fuera del rango observado. La curva se promedia sobre juegos con precio conocido.
- Idiomas: anclajes de 1, 6 y 11 idiomas, con al menos 10 juegos en cada valor. Las curvas de idiomas y número de géneros usan valores observados con al menos 10 juegos y se promedian sobre filas con dato del predictor.
- Historial: cuantiles 25 y 75 de `dev_pct_pos_previo` entre juegos con historial calificado, con al menos `config.MIN_JUEGOS_SUBGRUPO` juegos y cuantiles distintos. Las curvas de precio e historial usan 25 puntos entre los cuantiles 5 y 95, además de los anclajes con soporte.
- Contrastes binarios: se requieren al menos 10 juegos en cada nivel (0 y 1). Cada PDP usa las filas de validación con un valor binario conocido. Si falta soporte, no se decide la hipótesis correspondiente. No se impone una interpretación causal ni se exige significancia de las diferencias PDP.
- Se verifica la marca de S2-07, las columnas exactas de ambos modelos, los app_id, objetivos y predicciones guardadas (tolerancias absolutas y relativas de 1e-9 para predicciones; objetivos de regresión con tolerancia absoluta 1e-9 y clasificación exacta). No se vuelve a entrenar ningún modelo real. Se registran las huellas SHA256 antes y después de interpretar.
- La figura de importancia individual muestra las 20 primeras variables; el CSV conserva todas. El simulacro usa 600 filas sintéticas y escribe en una carpeta temporal, no en `reports/`.

Las decisiones sobre soporte y anclajes son criterios operativos nuevos de S2-08, no acuerdos previos. Se mantienen las limitaciones de las PDP univariadas (por ejemplo, precio logarítmico y rango de precio o indicador de gratuidad pueden quedar en combinaciones incompatibles).

## Evidencia preliminar y complementaria

Fuente: `03-analisis-exploratorio.md`, §§5, 6 y 9, y `01-planteamiento.md`, tabla 4.2. El EDA incluyó el periodo de prueba.

- H1: Spearman con `pct_pos` de 0.475 (desarrollador) y 0.451 (publisher); 32.5 % de la muestra tiene historial calificado de desarrollador.
- H2: diferencias contra la cohorte de −0.108 (Massively Multiplayer), −0.068 (Early Access) y +0.010 (Casual).
- H3: 5–20 USD, +0.012 a +0.016; gratis y menos de 5 USD, alrededor de −0.01; 40 USD o más, −0.027.
- H4: Spearman con `dif_cohorte` de +0.011; 11 o más idiomas +0.010 frente a −0.004 con uno.
- H5: Remote Play on TV +0.056; tener logros +0.044 sobre no tenerlos; Steam Cloud y Full controller support por encima de su cohorte.
- H6: Windows en 100 % de la muestra; Mac y Linux asociados a +0.052 y +0.053 respecto a su cohorte.

Se incorpora `06b_lasso_coeficientes.csv` como segunda fuente de importancia, distinguiendo los coeficientes de un modelo lineal de las importancias del HGB. La ablación de ficha (`07_grupos_finales.csv`) reporta ΔRMSE = 0.0005377691 y EE = 0.0005418101; no permite aislar plataformas.

## Limitaciones

Importancia no implica causalidad. Precio, categorías e idiomas son Pre*: representan la fotografía de la tienda, no necesariamente el momento del lanzamiento. El historial usa reseñas acumuladas de juegos anteriores y no instantáneas a la fecha del lanzamiento; la regla de madurez reduce pero no elimina este problema. Las PDP univariadas pueden romper relaciones entre predictores correlacionados o derivados. El modelo describe juegos con al menos 50 reseñas, no todo el catálogo. La validación formó parte del reajuste final. Los contrastes de H1–H6 son operativos y descriptivos, no seis pruebas poblacionales de hipótesis.

## Resultados

Pendiente de ejecución de S2-08. No se han calculado importancias ni curvas para esta versión de las reglas.
