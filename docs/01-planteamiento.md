---
titulo: Planteamiento del problema (§3 y §4 del reporte)
estado: borrador (S1-R1)
datos: versión congelada del 2026-11-24 (151,023 filas)
notebook: 
actualizado: 2026-11-30
acuerdos: [A-008, A-012, A-014, D-002, D-003, D-004, D-005, D-006, D-007, D-008, D-009, D-010, D-011, D-012, D-013, D-014, D-020, D-021, D-022, D-027, D-033, D-034, D-036]
---

# Planteamiento del problema

> [!note] Notas del borrador (borrar antes de entregar)
> - Borrador de S1-R1: §3 Introducción y contexto y §4 Formulación y objetivos. Numeración de tablas «3.x» y «4.x», para no chocar con las Figuras 1 a 15 de la §6 ni con las 7.x de la §7.
> - Todas las cifras usan la versión congelada del 2026-11-24 (A-008) y salen de [03-analisis-exploratorio.md](03-analisis-exploratorio.md), de las decisiones 0001 a 0004 y del notebook 02a, que se volvió a ejecutar con esa versión (A-012).
> - Las hipótesis H1 a H6 conservan su texto original; solo se agregan la evidencia del EDA y el estado (§4.6).
> - Las referencias salen de la revisión de literatura del 2026-11-21. Falta pasarlas a `references/referencias.bib` y darles el formato que se acuerde en A-013.
> - Periodo de la muestra (0004) y umbral de reseñas (0002) aceptados el 2026-12-03 (D-033 y D-034). La Tabla 4.1 coincide con la partición regenerada con S1-04 integrado (`reports/metrics/03_particion_cortes.csv`).

---

## 3. Introducción y contexto

### 3.1 Un mercado cada vez más saturado

Steam, la tienda de Valve, es uno de los principales canales de distribución digital de videojuegos para PC. Cada año se publican en ella más títulos: en el conjunto de datos del proyecto, la cohorte de 2015 tiene 2,461 lanzamientos y la de 2024 tiene 19,748 ([EDA §3](03-analisis-exploratorio.md)). La atención de los jugadores no crece al mismo ritmo, así que se reparte entre más juegos. En 2015, el 77 % de los lanzamientos llegó a 50 reseñas; en 2024, solo el 16 %. A esto se suma la competencia del catálogo existente: según una encuesta de 2024 a 3,000 jugadores de Estados Unidos, el 64 % del tiempo de juego se dedica a títulos con más de un año en el mercado (McKinsey & Company: [Sehdev et al., 2026](https://www.mckinsey.com/industries/technology-media-and-telecommunications/our-insights/gamings-next-growth-era-unlocking-the-value-of-attention)).

Quien financia o desarrolla un juego tiene que tomar varias decisiones **antes del lanzamiento**: cuánto cobrar, qué géneros y funciones incluir, a cuántos idiomas traducir y en qué sistemas operativos publicar. En ese momento no existe ninguna de las señales que después se usan para juzgar el resultado, como las reseñas, los propietarios estimados, los jugadores simultáneos o la calificación de Metacritic.

### 3.2 Qué se sabe sobre el éxito de un videojuego

La literatura académica y de la industria asocia el éxito comercial de un juego con cuatro grupos de factores. Casi todos los hallazgos son asociaciones, no efectos causales.

- **Calidad percibida.** Es el factor que más se repite. En un estudio de 1,480 juegos, las reseñas de críticos influyeron en las ventas más que el boca a boca ([Cox y Kaimann, 2014](http://groups.uni-paderborn.de/wp-wiwi/RePEc/pdf/dispap/DP10.pdf)). En Steam, entre los juegos de 2024–2025, los que convirtieron sus listas de deseos (*wishlists*) en ventas por encima de lo esperado tuvieron una mediana de 91 % de reseñas positivas en su primera semana, contra 67 % de los que quedaron por debajo (GameDiscoverCo vía GameDev Reports: [Byshonkov, 2025](https://gamedevreports.substack.com/p/gamediscoverco-the-state-of-steam)).
- **Marca y reputación.** Ser secuela o franquicia, tener un editor grande y salir en una plataforma popular se asocian con más ventas ([Cox, 2014](https://onlinelibrary.wiley.com/doi/10.1002/mde.2608); [Marchand y Weber, 2025](https://journals.sagepub.com/doi/full/10.1177/10949968241274693)).
- **Demanda previa al lanzamiento.** Los seguidores en Steam fueron el predictor más fuerte de los ingresos estimados en un estudio que cruzó datos de Steam, Twitch y Metacritic ([Ma, 2025](https://onlinelibrary.wiley.com/doi/10.1155/ijcg/5776632)), y las búsquedas previas en Google mejoran el pronóstico de ventas ([Schaer, Kourentzes y Fildes, 2026](https://ideas.repec.org/a/eee/ejores/v333y2026i1p88-100.html)).
- **Diseño y modelo de negocio.** En Steam, Early Access, los logros y los géneros de acción y simulación se asocian con más ingresos estimados; *free-to-play* e *indie*, con menos ([Ma, 2025](https://onlinelibrary.wiley.com/doi/10.1155/ijcg/5776632)). Las reseñas durante Early Access son en promedio más positivas, aunque menos jugadores las escriben ([Lin, Bezemer y Hassan, 2018](https://link.springer.com/article/10.1007/s10664-017-9531-3)). Ma mide ingresos y este proyecto mide recepción, que no siempre van juntos: en nuestros datos, los juegos en Early Access quedan 0.068 por debajo de la proporción positiva de su cohorte ([EDA §5](03-analisis-exploratorio.md)).

Varias de estas señales no están en los datos públicos de la tienda: seguidores, listas de deseos (*wishlists*), búsquedas y presupuesto de marketing. El proyecto se concentra en lo que sí está disponible para cualquier juego: precio, géneros, categorías de Steam, idiomas, sistemas operativos, fecha de lanzamiento e historial del desarrollador.

### 3.3 Relevancia

Steam no publica cifras de ventas. La industria las aproxima con el número de reseñas multiplicado por un factor, que para los juegos lanzados en 2020 tiene una mediana de 38 ventas por reseña, con la mayoría entre 20 y 60, según datos de ventas que enviaron 237 desarrolladores (GameDiscoverCo: [Carless, 2020](https://newsletter.gamediscover.co/p/how-that-game-sold-on-steam-using)). La proporción de reseñas positivas, en cambio, se publica para cada juego y es la medida de recepción que ven los compradores en la ficha de la tienda.

Para un inversionista o un estudio, saber qué decisiones de producto acompañan a una buena recepción, comparada con la de los juegos del mismo año, sirve para tres cosas: evaluar un proyecto antes de financiarlo, priorizar funciones durante el desarrollo y fijar expectativas realistas para el lanzamiento.

### 3.4 Dificultades del problema

- **Sesgo de antigüedad.** El número de reseñas crece con el tiempo en la tienda. El 98.7 % de los juegos con menos de un año en ella no tiene reseñas, y la mediana sube a 351 en los juegos con 12 años ([antigüedad vs. reseñas](../reports/metrics/antiguedadVsResenas_resumen.csv)). Comparar volúmenes de reseñas entre años mezcla éxito con exposición; por eso el objetivo es una proporción y no un conteo ([0001](decisiones/0001-variable-objetivo.md)).
- **La recepción cambia según el año de lanzamiento.** La media de la proporción de reseñas positivas sube de 0.713 en 2014 a 0.834 en 2024 ([EDA §4](03-analisis-exploratorio.md)). Un modelo evaluado con juegos de todas las épocas mezclados sobreestimaría su desempeño.
- **Fuga de información.** Once columnas se generan después del lanzamiento: reseñas, propietarios estimados, tiempos de juego, jugadores simultáneos y Metacritic, entre otras. Las etiquetas de usuarios y las *Steam Trading Cards* también dependen del éxito. Ninguna puede usarse como predictor, y tampoco `dlc_count`, que guarda el número actual de DLC y no el del lanzamiento; `positive` y `negative` solo construyen el objetivo (D-012).
- **Datos que no son estáticos.** El precio, los idiomas, las categorías, los logros, el sitio web y el correo de soporte son los de la tienda el día de la descarga, no necesariamente los del lanzamiento. Estas variables se marcan como Pre\* (D-010 y D-027).
- **Alta cardinalidad.** Hay 94,211 desarrolladores y 79,912 distribuidores, casi todos con un solo juego, así que el nombre no sirve como variable directa ([EDA §6](03-analisis-exploratorio.md)).

---

## 4. Formulación y objetivos

### 4.1 Pregunta de investigación

**Pregunta principal:** ¿qué factores, disponibles antes del lanzamiento, se asocian con una mayor probabilidad de que un juego nuevo en Steam tenga buena recepción, comparado con los juegos lanzados en su mismo periodo?

**Preguntas secundarias:**

1. ¿Qué tanto mejora un modelo con factores previos al lanzamiento frente a una referencia que solo usa la tasa base de su cohorte?
2. ¿Qué peso tienen las decisiones de producto (precio, géneros, categorías, idiomas, plataformas) frente al historial del desarrollador?
3. ¿Los factores asociados con la recepción son los mismos que se asocian con la tracción (volumen de reseñas)?

### 4.2 Objetivos

**Objetivo general.** Construir y evaluar un modelo de aprendizaje de máquina que estime la proporción de reseñas positivas de un juego de Steam solo con información disponible antes de su lanzamiento, e identificar qué factores explican esa estimación.

**Objetivos específicos:**

1. Integrar una versión única y reproducible de los datos (A-008) y limpiarla con reglas documentadas ([04-estrategia-limpieza.md](04-estrategia-limpieza.md)).
2. Construir variables previas al lanzamiento por bloques (precio, fecha, ficha, géneros, categorías, idiomas e historial del desarrollador y del publisher) sin fuga de información.
3. Comparar modelos contra referencias simples con una partición temporal que simule la predicción de lanzamientos futuros ([0003](decisiones/0003-particion-temporal.md)).
4. Medir la contribución de cada bloque de variables mediante ablación, con y sin las variables Pre\* (D-010) y con y sin el historial del desarrollador y del publisher (D-009, A-014).
5. Traducir los factores más relevantes en recomendaciones para estudios e inversionistas.

### 4.3 Definición de éxito

El éxito se mide con la **proporción de reseñas positivas** (`y_pct_pos`), acordada como objetivo principal el 2026-11-22 y confirmada el 2026-11-25 ([0001](decisiones/0001-variable-objetivo.md), D-003):

$$
p_i = \frac{\text{positive}_i}{\text{positive}_i + \text{negative}_i}
$$

Se prefirió al precio y a los propietarios estimados porque estos son poco confiables como medida de resultado: `estimated_owners` viene en rangos amplios.

Para que la medida sea comparable entre juegos:

- **Mínimo de reseñas.** Solo entran juegos con al menos 50 reseñas (D-014, confirmado por D-034). Con ese umbral la desviación de la proporción baja de 0.238 (todos los juegos con reseñas) a 0.156 y la muestra conserva el 29.9 % del universo hasta 2024 ([0002](decisiones/0002-minimo-de-resenas.md)). La sensibilidad de S1-12 con 30 y 100 reseñas respalda el valor.
- **Comparación con la cohorte.** La diferencia contra la media del año (`dif_cohorte`) y el percentil dentro del año se usan para analizar y como objetivos secundarios, no como predictores (D-013).
- **Sin ponderación.** Los juegos de la muestra no se ponderan por su número de reseñas (D-008).
- **Objetivo secundario de clasificación.** La etiqueta `y_bueno` indica si el juego está en el cuartil superior de su cohorte; es más fácil de explicar a inversionistas.

La distribución de `y_pct_pos` en la muestra es asimétrica a la izquierda (media 0.782, mediana 0.817), por lo que se reportará el MAE además del RMSE. El volumen de reseñas no es el objetivo, pero se conserva como medida de tracción, porque gustar y vender son cosas distintas.

### 4.4 Alcance y restricciones

**Alcance**

- **Unidad de análisis:** un juego publicado en Steam. Se excluye el software que no es juego, como *Animation & Modeling* o *Design & Illustration*.
- **Periodo:** juegos lanzados hasta 2024, sin año de inicio, con un análisis de sensibilidad desde 2019 ([0004](decisiones/0004-periodo-de-la-muestra.md), D-033). Se excluyen 2025 y 2026 porque aún no acumulan reseñas suficientes (D-002); con eso no hace falta una regla de antigüedad mínima (D-021).
- **Muestra de modelado:** 28,708 juegos (al menos 50 reseñas, hasta 2024) de un universo limpio de 95,904 juegos hasta 2024 ([EDA §2](03-analisis-exploratorio.md)). La cifra se confirmó con el filtro de no-juegos de S1-04 ya integrado (#30).
- **Predictores:** solo atributos conocidos antes del lanzamiento.
    - De la ficha: precio, géneros, etiquetas de marketing (Indie, Early Access, Free to Play) tratadas aparte de los géneros, categorías de Steam, idiomas y plataformas (Mac, Linux y número de plataformas; Windows queda fuera como variable individual porque es casi constante, D-036).
    - De la fecha: mes y día de la semana del lanzamiento. Ni el año ni la antigüedad son predictores, aunque sí se permiten predictores relativos a la cohorte, como el percentil del precio (D-013).
    - Del historial: desempeño previo del desarrollador y del publisher, nunca su nombre (D-006). Se calcula solo con juegos previos que llevan al menos 12 meses en la tienda y alcanzan el umbral de reseñas, con un indicador para los juegos sin historial (D-011).
    - Los textos de descripciones y reseñas no se usan (D-007).
- **Evaluación:** partición temporal 70/15/15 por fecha de lanzamiento (D-020), como muestra la Tabla 4.1.

**Tabla 4.1.** Partición temporal de la muestra ([0003](decisiones/0003-particion-temporal.md)).

| Conjunto | Juegos | Desde | Hasta | Media de `y_pct_pos` |
|---|---:|---|---|---:|
| Entrenamiento | 20,098 | 1997-06-30 | 2021-11-01 | 0.764 |
| Validación | 4,311 | 2021-11-02 | 2023-08-02 | 0.815 |
| Prueba | 4,299 | 2023-08-03 | 2024-12-31 | 0.831 |

La media sube de un conjunto al siguiente: el modelo se evalúa con juegos más recientes que los que vio al entrenar, como ocurriría con un lanzamiento real.

**Restricciones**

- **Asociación, no causalidad.** Los datos son observacionales y provienen de una sola fotografía de la tienda; los resultados indican qué factores acompañan a la buena recepción, no qué la provoca.
- **Variables ausentes.** El conjunto no incluye seguidores, *wishlists*, presupuesto de marketing ni búsquedas previas, que la literatura señala como predictores importantes (§3.2).
- **Estado actual contra estado al lanzamiento.** Que un dato esté hoy en la ficha no prueba que estuviera disponible el día del lanzamiento; se evalúa con la ablación de las variables Pre\*.
- **Sesgo de selección.** El mínimo de reseñas deja fuera los juegos que casi nadie compró, así que el modelo describe la recepción entre juegos que lograron cierta tracción, no la del catálogo completo.
- **Calidad de datos.** Se eliminan 82 fechas inválidas y 2 precios de 107,500 USD; en nueve columnas el 0 significa «sin dato» ([04-estrategia-limpieza.md](04-estrategia-limpieza.md)).

### 4.5 Justificación del uso de aprendizaje de máquina

El problema es de predicción supervisada: a partir de las características de un juego se estima una proporción continua (regresión) o la pertenencia al cuartil superior de su cohorte (clasificación). Cuatro rasgos del problema justifican un enfoque de aprendizaje de máquina frente a un análisis descriptivo o una regresión lineal simple:

1. **Muchos predictores.** Después de codificar géneros, categorías e idiomas, cada juego se describe con decenas de variables binarias y numéricas. Contrastarlas una a una multiplica las comparaciones y no captura su efecto conjunto.
2. **Relaciones no lineales e interacciones.** El EDA muestra que el precio no tiene una relación monótona con la recepción (los precios medios superan a los gratuitos y a los muy caros) y que el efecto del multijugador en línea es contrario al de otras categorías. Modelos como los bosques aleatorios o el *gradient boosting* capturan esas formas sin especificarlas de antemano.
3. **Evaluación fuera de muestra.** La pregunta de interés es cómo le irá a un juego que todavía no sale. La partición temporal y las métricas en el conjunto de prueba (RMSE, MAE y su sesgo) responden directamente a esa pregunta, cosa que un ajuste dentro de la muestra no hace.
4. **Interpretabilidad.** La importancia por permutación, las curvas de dependencia parcial y la ablación por bloques permiten pasar del pronóstico a los factores y contrastar las hipótesis de la §4.6.

Todo modelo debe superar dos referencias. La más simple es predecir la media del conjunto de entrenamiento, que da un RMSE de 0.150 en prueba con un sesgo de +0.067. La segunda es la tasa base de la cohorte, estimada con la media del año anterior ([0003](decisiones/0003-particion-temporal.md)).

### 4.6 Hipótesis

**Hipótesis nula general.** Una vez controlada la cohorte de lanzamiento, los factores previos al lanzamiento no mejoran la predicción de `y_pct_pos` en el conjunto de prueba (lanzamientos del 2023-08-03 al 2024-12-31) frente a la tasa base de la cohorte, medida con la media del año anterior.

**Hipótesis de trabajo.** Se formularon antes del análisis exploratorio y su texto no se modifica. Las columnas *Evidencia del EDA* y *Estado* resumen lo observado en la muestra (28,708 juegos) con `dif_cohorte`, la diferencia contra la media del año de lanzamiento. Esa evidencia es **preliminar**: se calculó con toda la muestra, incluido el periodo de prueba, y por eso no sustituye al contraste formal del Sprint 2 en el conjunto de prueba.

**Tabla 4.2.** Hipótesis de trabajo y evidencia preliminar del análisis exploratorio ([EDA §5, §6 y §9](03-analisis-exploratorio.md)).

| ID | Hipótesis | Variables (bloque) | Cómo se evalúa | Evidencia del EDA | Estado |
|---|---|---|---|---|---|
| H1 | El historial del desarrollador es el factor con mayor asociación: quienes ya tuvieron juegos bien recibidos tienden a repetir. | `dev_`, `pub_` (D-011: solo juegos previos con ≥ 12 meses y ≥ 50 reseñas) | Importancia en el modelo; ablación con y sin historial; partición agrupada por desarrollador para descartar memorización | Spearman de 0.475 con `pct_pos` y 0.43 con `dif_cohorte`, el más alto de todos los predictores. Solo el 33 % de la muestra tiene historial calificado. Publisher: 0.451, muy parecido al del desarrollador (0.82 entre ambos) | Respaldada (preliminar). Cobertura limitada: requiere un indicador de juegos sin historial |
| H2 | La recepción varía por género, y las etiquetas de marketing (Indie, Early Access, Free to Play) tienen un efecto distinto al del género. | `gen_` | Efectos parciales en el modelo; comparación por grupo con `dif_cohorte` | *Massively Multiplayer* −0.108, *Early Access* −0.068, *Casual* +0.010. Early Access y Free To Play se comportan distinto del tipo de juego. Número de géneros: Spearman −0.12 | Respaldada (preliminar) |
| H3 | El precio tiene una relación no lineal con la recepción: los juegos gratuitos y los de precio muy bajo o muy alto se reciben distinto que los de precio medio. | `precio_` (Pre\*) | Curvas de dependencia parcial; ablación con y sin Pre\* | De 5 a 20 USD: +0.012 a +0.016; menos de 5 USD y gratis: alrededor de −0.01; 40 USD o más: −0.027. Spearman del log-precio: +0.044 | Respaldada en la forma, con efecto pequeño. Es el precio actual, no el del lanzamiento |
| H4 | Traducir a más idiomas se asocia con mejor recepción, con rendimientos decrecientes. | `idi_` (Pre\*) | Dispersión por cohorte (A-007) y efecto parcial | Spearman de +0.011 con `dif_cohorte`; 11 o más idiomas: +0.010, contra −0.004 con un solo idioma | Débil (preliminar). Se revisa con la normalización de idiomas de S1-06 |
| H5 | Las funciones de la plataforma (logros, Steam Cloud, soporte de control) se asocian con mejor recepción como señal de cuidado en el producto. | `cat_` (Pre\*), `ficha_tiene_logros` | Importancia y efecto parcial de cada categoría | *Remote Play on TV* +0.056; *Steam Workshop*, *Steam Leaderboards*, *Steam Cloud* y *Full controller support* por encima de su cohorte. Logros: +0.044 sobre no tenerlos. Las categorías multijugador en línea quedan por debajo (−0.041) | Respaldada (preliminar). Las categorías y los logros son más frecuentes en juegos viejos: posible acumulación posterior al lanzamiento |
| H6 | La plataforma (Windows, Mac, Linux) aporta poco, porque casi todos los juegos salen en Windows. | `ficha_mac`, `ficha_linux`, `ficha_n_plataformas` | Importancia por permutación cercana a cero | Windows está en el 100 % de la muestra, pero Mac (28.5 % de los juegos) y Linux (19.0 %) se asocian con +0.052 y +0.053 en `dif_cohorte` (Spearman de 0.17 y 0.15) | No respaldada (preliminar). Mac y Linux serían un indicador del esfuerzo del estudio; Windows no discrimina |

Las hipótesis se contrastan en el Sprint 2 con el modelo final, en el conjunto de prueba. Si alguna no se sostiene, se informa como resultado, sin cambiar su redacción.

---

## Referencias

- Byshonkov, D. (2025, 3 de noviembre). *GameDiscoverCo: The state of Steam wishlist conversions (2024–2025)*. GameDev Reports. https://gamedevreports.substack.com/p/gamediscoverco-the-state-of-steam
- Carless, S. (2020, 3 de agosto). *How that game sold on Steam, using the "NB number"*. The GameDiscoverCo newsletter. https://newsletter.gamediscover.co/p/how-that-game-sold-on-steam-using
- Cox, J. (2014). What makes a blockbuster video game? An empirical analysis of US sales data. *Managerial and Decision Economics*, *35*(3), 189–198. https://doi.org/10.1002/mde.2608
- Cox, J. y Kaimann, D. (2014, agosto). *The signaling effect of critics: Do professionals outweigh word-of-mouth? Evidence from the video game industry* (Working Papers Dissertations n.º 10; la portada lo numera como Working Paper n.º 2015-01). Faculty of Business Administration and Economics, Paderborn University. http://groups.uni-paderborn.de/wp-wiwi/RePEc/pdf/dispap/DP10.pdf
- Lin, D., Bezemer, C.-P. y Hassan, A. E. (2018). An empirical study of early access games on the Steam platform. *Empirical Software Engineering*, *23*(2), 771–799. https://doi.org/10.1007/s10664-017-9531-3
- Ma, J. (2025). Unveiling success drivers in gaming: A machine learning study across Steam, Twitch, and Metacritic. *International Journal of Computer Games Technology*, *2025*(1), artículo 5776632. https://doi.org/10.1155/ijcg/5776632
- Marchand, A. y Weber, N. R. (2025). How star power drives video game success. *Journal of Interactive Marketing*, *60*(3), 237–249. https://doi.org/10.1177/10949968241274693 (publicado en línea el 30 de octubre de 2024)
- Schaer, O., Kourentzes, N. y Fildes, R. (2026). Analogy-based life cycle forecasts with pre-release buzz. *European Journal of Operational Research*, *333*(1), 88–100. https://doi.org/10.1016/j.ejor.2025.12.003
- Sehdev, A., Macdonald, C., Ahuja, K., Dixit, P., Otobe, I., Weaving, K. y McCann, S. (2026, 5 de marzo). *Gaming's next growth era: Unlocking the value of attention*. McKinsey & Company. https://www.mckinsey.com/industries/technology-media-and-telecommunications/our-insights/gamings-next-growth-era-unlocking-the-value-of-attention
