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

Configuración propuesta `config.INTERPRETACION`, fijada en este protocolo antes de la corrida real y solicitada a Filiberto. Mientras se integra el cambio oficial, un lanzador externo al repositorio puede cargar en memoria exactamente el mismo diccionario, sin modificar `config.py`. El script versionado sigue leyendo exclusivamente `config.INTERPRETACION`. La corrida registra los parámetros efectivos en `08_verificacion_modelo.json`; se comprobará su igualdad con la configuración oficial antes de integrar el PR. Si difieren, se documentará la discrepancia y no se ajustarán las reglas en función de resultados de prueba. Se fijan los siguientes valores:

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

### Verificación y reproducibilidad

La interpretación real se ejecutó el 10 de diciembre de 2026, después del commit `90357bf` que registró el protocolo. La corrida cargó en memoria el diccionario documentado arriba, porque `config.INTERPRETACION` aún no estaba en `main`. Ese diccionario se integró después a `config.py` con el PR #92, y los parámetros efectivos registrados en `08_verificacion_modelo.json` son idénticos a los de `config.INTERPRETACION` en `main`, así que no fue necesario repetir la corrida. El script verificó 4,299 juegos y 81 predictores; recuperó el RMSE original de 0.124371525, con diferencia máxima absoluta de 0 en las predicciones del regresor y 1.11 × 10⁻¹⁶ en las probabilidades del clasificador. No se reentrenaron los modelos reales. Fuente: `08_verificacion_modelo.json` (resumen mostrado también en el notebook 08).

### Importancia predictiva en prueba

**Tabla 8b.1. Importancia por permutación de los seis bloques del regresor congelado.** Diez permutaciones por bloque; RMSE de referencia 0.124372.

| Bloque | Predictores | ΔRMSE medio | Desv. | IC 95 % inferior | IC 95 % superior |
|---|---:|---:|---:|---:|---:|
| Categorías | 44 | 0.006688 | 0.000632 | 0.006236 | 0.007140 |
| Géneros | 15 | 0.005259 | 0.000453 | 0.004936 | 0.005583 |
| Publisher | 6 | 0.003635 | 0.000338 | 0.003393 | 0.003878 |
| Idiomas | 7 | 0.003223 | 0.000360 | 0.002965 | 0.003481 |
| Desarrollador | 4 | 0.001886 | 0.000300 | 0.001671 | 0.002101 |
| Precio | 5 | 0.000663 | 0.000276 | 0.000465 | 0.000860 |

Fuente: `08_importancia_grupos.csv`.

![Importancia agrupada en prueba](../reports/figures/08_importancia_grupos.png)

**Figura 8b.1.** Importancia de los bloques en prueba, con IC t entre permutaciones. Fuente: `08_importancia_grupos.csv`.

Las categorías y los géneros son los bloques cuya perturbación más deteriora el desempeño del regresor. Los seis bloques tienen ΔRMSE positivo e IC entre permutaciones por encima de cero. El historial de publisher supera al de desarrollador cuando se consideran sus bloques por separado. Esto no niega el valor del historial ni constituye una comparación causal; los tamaños de los bloques difieren y los predictores pueden compartir información.

**Tabla 8b.2. Cinco predictores con mayor importancia individual.**

| Predictor | ΔRMSE medio | IC 95 % inferior | IC 95 % superior |
|---|---:|---:|---:|
| `precio_log` | 0.004661 | 0.004435 | 0.004887 |
| `precio_pct_cohorte` | 0.003367 | 0.003053 | 0.003681 |
| `idi_n_audio` | 0.002323 | 0.002064 | 0.002583 |
| `pub_pct_pos_previo` | 0.002306 | 0.002095 | 0.002517 |
| `dev_pct_pos_previo` | 0.001836 | 0.001621 | 0.002052 |

Fuente: `08_importancia_permutacion.csv` (81 filas).

![Importancia individual en prueba](../reports/figures/08_importancia_permutacion.png)

**Figura 8b.2.** Veinte predictores con mayor ΔRMSE individual, con IC t entre permutaciones. Fuente: `08_importancia_permutacion.csv`.

Aunque precio tiene la menor importancia agrupada, `precio_log` y `precio_pct_cohorte` encabezan la importancia individual. No hay contradicción matemática: las importancias no son aditivas y una permutación individual puede romper las relaciones entre variables derivadas de un mismo atributo, generando combinaciones poco realistas. Al permutar el bloque completo se preservan sus relaciones internas. La diferencia debe interpretarse con esta reserva, no como una demostración de que el precio sea el factor dominante.

### Dependencia parcial en validación

![Curvas de dependencia parcial en validación](../reports/figures/08_dependencia_parcial.png)

**Figura 8b.3.** Dependencia parcial de precio logarítmico, número de idiomas, número de géneros e historial del desarrollador. Fuente: `08_dependencia_parcial.csv`; valores operativos en `08_anclas.csv`.

Las curvas muestran una tendencia descendente para el precio logarítmico (con las demás columnas de precio fijas) y el número de géneros, una relación no monótona para el número de idiomas (con las demás columnas de idiomas fijas) y una tendencia ascendente para el historial calificado del desarrollador. La curva de idiomas contiene puntos observados muy separados en la cola; los segmentos entre ellos son un recurso gráfico, no evidencia de predicciones evaluadas en todos los valores intermedios. El valor cero en un conteo puede reflejar ausencia de información y no necesariamente ausencia de géneros o idiomas. No se extrapolan conclusiones de la PDP a intervenciones reales.

**Tabla 8b.3. Predicciones y contrastes operativos en validación.**

| Ancla o contraste | Predicción media o diferencia 1 − 0 | Soporte |
|---|---:|---:|
| `precio_log` en 0 USD | 0.825383 | 305 |
| `precio_log` en 5 USD | 0.804919 | 419 |
| `precio_log` en 10 USD | 0.796510 | 451 |
| `precio_log` en 20 USD | 0.796333 | 561 |
| `precio_log` en 40 USD | 0.788197 | 121 |
| 1 idioma | 0.807904 | 1,232 |
| 6 idiomas | 0.798843 | 226 |
| 11 idiomas | 0.806513 | 210 |
| Historial, cuantil 25 (0.753716) | 0.801316 | 1,663 |
| Historial, cuantil 75 (0.888855) | 0.833226 | 1,663 |
| Casual | +0.017382 | 1,484 |
| Massively Multiplayer | −0.030573 | 114 |
| Early Access | −0.035210 | 384 |
| Steam Achievements | +0.007874 | 1,310 |
| Steam Cloud | +0.019336 | 2,134 |
| Full controller support | +0.014359 | 1,606 |

Fuente: `08_anclas.csv`. Soporte según el protocolo: vecindad de precio, frecuencia exacta de idiomas, tamaño del subconjunto con historial o menor frecuencia de los dos niveles binarios. No es el tamaño de muestra de cada predicción promedio. Todos los anclajes cumplen el criterio de soporte. Las filas de precio fijan solo `precio_log` en el log1p del precio indicado y dejan con su valor original las demás columnas del bloque (`precio_es_gratis`, `precio_pct_cohorte`, `precio_rango` y `precio_sin_dato`). Por eso la fila de 0 USD no describe juegos gratuitos, sino juegos de validación con `precio_log = 0` y su indicador de gratuidad y precio relativo originales; lo mismo vale para los demás anclajes. El soporte cuenta juegos reales cerca de cada precio, pero la predicción se promedia sobre todos los juegos de validación con precio conocido.

### Contraste de las hipótesis de trabajo

**Tabla 8b.4. Resultados de H1–H6 según las reglas previas.** Se conserva la redacción de las hipótesis en la tabla 4.2 del planteamiento y en `08_contraste_hipotesis.csv`.

| ID | Estado | Evidencia del modelo congelado y de validación | Evidencia preliminar del EDA |
|---|---|---|---|
| H1 | No respaldada | Desarrollador: ΔRMSE 0.001886 (quinto bloque); categorías y otros bloques lo superan con IC separados. La PDP de historial aumenta 0.031910 entre Q25 y Q75. | Spearman de desarrollador 0.475 y publisher 0.451 con pct_pos. |
| H2 | No concluyente | Géneros de juego: ΔRMSE 0.003217, IC [0.002957, 0.003477]; marketing: −0.000081, IC [−0.000186, 0.000024]. Los contrastes de Casual, MMO y Early Access sí siguen el patrón previsto. | Casual +0.010; MMO −0.108; Early Access −0.068 respecto a la cohorte. |
| H3 | No concluyente | ΔRMSE de precio positivo; con solo `precio_log` modificado, las predicciones en 10 y 20 USD quedan por debajo de 0 y 5 USD, pero por encima de 40 USD: no se cumple ninguna de las dos reglas extremas predefinidas. | Mejor recepción para 5–20 USD. |
| H4 | No respaldada | Idiomas: ΔRMSE 0.003223; con solo `idi_n_idiomas` modificado, cambios 1→6 de −0.009061 y 6→11 de +0.007670; cambio neto −0.001391. | Asociación débil y positiva (Spearman 0.011 respecto a la cohorte). |
| H5 | Respaldada | Categorías: ΔRMSE 0.006688; los tres contrastes binarios son positivos (+0.007874, +0.019336, +0.014359). | Funciones de Steam por encima de su cohorte; logros +0.044. |
| H6 | No concluyente | No se puede calcular importancia directa de las plataformas porque ficha quedó fuera del regresor. Ablación de ficha: ΔRMSE 0.000538, EE 0.000542. | Windows en 100 % de la muestra; Mac +0.052 y Linux +0.053 respecto a la cohorte. |

Fuentes: `08_contraste_hipotesis.csv`, `08_importancia_grupos.csv`, `08_importancia_subgrupos.csv`, `08_anclas.csv`, `07_grupos_finales.csv` y `01-planteamiento.md` (tabla 4.2; evidencia del EDA).

El historial es útil, pero H1 exigía que desarrollador ocupara el primer lugar, condición que no se cumple. En H2, la señal positiva de géneros de juego no basta para respaldar la hipótesis compuesta que exige también señal positiva de marketing. En H3, la curva no reproduce la forma esperada de mejores predicciones para precios medios: el estado sigue siendo no concluyente por la regla previa, no por falta de soporte ni porque se haya demostrado esa forma. Además, la curva solo mueve `precio_log`: como bloque, precio tiene un ΔRMSE de 0.000663, mientras que `precio_log` y `precio_pct_cohorte` por separado tienen 0.004661 y 0.003367 (Tablas 8b.1 y 8b.2). Esa diferencia indica que el regresor usa la relación entre las columnas de precio, de modo que la forma de la curva no equivale al efecto de cambiar el precio de un juego. H3 debe leerse como una conclusión sobre `precio_log` con el resto del bloque fijo. En H4, el incremento neto de 1 a 11 idiomas es negativo, por lo que no se respalda la relación creciente con rendimientos decrecientes. Esto no descarta que otras variables de idiomas sean predictivas, como `idi_n_audio`. La curva solo mueve `idi_n_idiomas` y deja con su valor original las demás columnas del bloque (`idi_n_audio` y los indicadores `idi_tiene_*`), así que un juego con 11 idiomas en la curva conserva, por ejemplo, su número original de idiomas con doblaje. Además, `idi_n_idiomas` es la tercera columna del bloque en importancia individual (ΔRMSE 0.000734), por debajo de `idi_n_audio` (0.002323) y de `idi_tiene_ruso` (0.001174) (`08_importancia_permutacion.csv`). La señal del bloque idiomas (ΔRMSE 0.003223) proviene sobre todo de esas otras columnas, de modo que H4 debe leerse como una conclusión sobre `idi_n_idiomas` con el resto del bloque fijo, no sobre traducir el juego a más idiomas en general. H5 es la única hipótesis respaldada por el criterio fijado: las funciones de Steam consideradas se asocian con mayores predicciones. H6 no se puede evaluar directamente; la ausencia de plataformas en el modelo no equivale a importancia nula. El balance es una hipótesis respaldada, dos no respaldadas y tres no concluyentes. No se modificaron las reglas después de conocer las salidas.

### Lasso como segunda fuente de importancia

**Tabla 8b.5. Diez mayores coeficientes de Lasso en valor absoluto (S2-02).**

| Predictor | Coeficiente Lasso |
|---|---:|
| `precio_pct_cohorte` | +0.036238 |
| `pub_pct_pos_previo` | +0.025333 |
| `precio_es_gratis` | +0.017931 |
| `cat_steam_cloud` | +0.013676 |
| `dev_pct_pos_previo` | +0.012464 |
| `gen_mkt_EarlyAccess` | −0.011553 |
| `gen_Casual` | +0.010690 |
| `precio_log` | −0.010438 |
| `gen_n_generos` | −0.009488 |
| `cat_multi_player` | −0.009337 |

Fuente: `06b_lasso_coeficientes.csv`, reproducida en `08_lasso_coeficientes.csv` (tabla completa de 101 predictores, 68 con coeficiente distinto de cero).

Los coeficientes de precio, historial, Steam Cloud y géneros ofrecen evidencia complementaria compatible con parte del análisis del HGB. En particular, los signos de Casual, Early Access y número de géneros coinciden con los patrones descritos arriba. Lasso asignó +0.008210 a `ficha_mac`, +0.004148 a `ficha_n_plataformas` y cero a `ficha_linux`; esto tampoco permite decidir H6 sobre el regresor congelado. Los coeficientes son de un modelo lineal distinto, con otro conjunto de predictores y regularización: no son ΔRMSE, no deben interpretarse como efectos causales ni sumarse a la importancia del HGB.

### Implicaciones y cautelas finales

La interpretación sugiere estudiar primero las decisiones de producto reflejadas en categorías y géneros, junto con el historial del publisher y del desarrollador cuando esté disponible. No justifica afirmar que agregar una función de Steam, cambiar el precio o traducir el juego provoque una mejora de recepción. La importancia mide dependencia predictiva del regresor congelado en la muestra de prueba; las PDP son descripciones del modelo en validación y pueden crear combinaciones de atributos incompatibles. Precio, idiomas y categorías son Pre*: sus valores proceden de la fotografía de la tienda, y podrían haber cambiado como consecuencia del éxito. El historial utiliza reseñas acumuladas de juegos previos, no instantáneas históricas a la fecha del lanzamiento. La regla de madurez no elimina ese riesgo. Los resultados se limitan a la muestra de juegos con al menos 50 reseñas y no describen ventas ni el éxito comercial de todo el catálogo.

El notebook 08 visualiza las tablas y figuras guardadas, sin volver a abrir prueba. Las cifras del reporte están redondeadas; los CSV conservan la precisión original. Los parámetros efectivos registrados en el JSON coinciden con `config.INTERPRETACION` en `main` (PR #92). La advertencia de deprecación de `set_index(verify_integrity=True)` en pandas 3 no interrumpió la ejecución ni alteró los resultados.
