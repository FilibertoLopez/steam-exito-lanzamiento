---
titulo: Preguntas probables de la presentación (S3-17)
ubicacion: reports/presentacion/preguntas.md
presentacion: reports/presentacion/presentacion.pptx
actualizado: 2026-12-12
---

# Preguntas probables

Cinco preguntas por bloque con su respuesta corta (30–45 s). Cualquier integrante debe poder contestarlas (lineamientos §4.3.2). Cada cifra sale de `reports/metrics/`.

## Bloque 5 · Evaluación y resultados (Alejandra, S3-16)

### 1. ¿Qué tan bueno es el modelo, en términos prácticos?

En juegos que no vio, el error típico (RMSE) es 0.1244, unos 12 puntos de la proporción de reseñas positivas. Es 8.3 % menor que el de la media de la cohorte previa (0.1357), 17.3 % menor que el de la media de entrenamiento (0.1504) y 3.8 % menor que el de la regresión lineal (0.1293). La mejora frente a la cohorte previa es estadísticamente clara (Δ −0.0113, IC de 95 % de −0.0136 a −0.0093), pero modesta en tamaño. Para encontrar juegos del cuartil superior, el AUC es 0.738: de cada 100 juegos que señala, 43 lo son, contra 26 si se eligieran al azar, y recupera dos de cada tres. Sirve para filtrar y comparar proyectos, no para prometer una cifra exacta. Fuente: `09_resultados_prueba.csv`, `09_contraste_h0.csv`, `09_resultados_prueba_clasificacion.csv`.

### 2. ¿Cómo evitaron la fuga de información?

En tres niveles. (1) Variables: solo entra lo que existe antes del lanzamiento; reseñas, propietarios, tiempo de juego y Metacritic se excluyen (D-012), y el año no es variable (D-013). (2) Partición temporal: entrenamos hasta nov 2021, validamos hasta ago 2023 y probamos con juegos posteriores, como un lanzamiento real; la imputación y el escalado viven dentro del `Pipeline`, así que se ajustan solo con entrenamiento. (3) Prueba: se abrió una sola vez, con el modelo congelado; el script se niega a correr si falta la etiqueta `candidato-v1` o si ya existe `09_prueba_ejecutada.json`, que guarda el commit, la fecha y la semilla. El riesgo que sí queda son las variables Pre\*: precio, categorías e idiomas reflejan la tienda de hoy, no la del lanzamiento (D-010, D-027), y lo reportamos como limitación.

### 3. ¿Esto es causal? ¿Si agrego Steam Cloud, mi juego tendrá mejores reseñas?

No. El modelo es predictivo: mide asociaciones. Un estudio que implementa Steam Cloud y control completo probablemente también cuida otros aspectos del juego que no observamos, y eso confunde el efecto. La importancia por permutación dice qué variables usa el modelo para predecir, no qué cambiaría al intervenir. Para un efecto causal haría falta un experimento o un diseño cuasi-experimental, fuera del alcance de este proyecto.

### 4. ¿Por qué el modelo subestima y qué pasa con juegos de 2025?

La proporción positiva media de Steam sube con el tiempo: 0.764 en entrenamiento, 0.815 en validación y 0.831 en prueba. El modelo aprende el nivel del pasado, así que en prueba subestima en promedio 0.024 y el sesgo crece por trimestre, de +0.018 (2023 T3) a +0.033 (2024 T4). Aun así ordena bien: en los diez deciles de calibración, las predicciones más altas corresponden a las proporciones observadas más altas. Para 2025 esperamos el mismo patrón: buen orden, nivel algo bajo. La solución es recalibrar el nivel con cada cohorte nueva; no lo hicimos para no volver a usar la prueba, y validar con lanzamientos de 2025 es el siguiente paso. Fuente: `09_errores_por_cohorte.csv`, `09_calibracion.csv`.

### 5. ¿Por qué creerle al intervalo de confianza si los juegos de un mismo estudio se parecen?

Por eso el bootstrap no remuestrea juegos sueltos sino desarrolladores completos: 1,000 remuestras sobre 3,788 desarrolladores, con las mismas remuestras para el modelo y para la cohorte previa. Así el intervalo respeta que los juegos de un mismo estudio no son independientes. La regla se fijó antes de abrir la prueba: rechazar H0 si el IC de ΔRMSE no incluye cero. El IC, de −0.0136 a −0.0093, queda lejos de cero, y el MAE da la misma conclusión (Δ −0.0110). Fuente: `09_contraste_h0.csv`.

### De reserva

- **¿Dónde falla más?** En Early Access, donde queda apenas peor que la cohorte previa (RMSE 0.150 frente a 0.147) y tiene el mayor sesgo (+0.051): el juego cambia después del lanzamiento y la ficha no lo refleja. También en Racing y Free to Play, con errores de 0.15 a 0.16 (`09_errores_por_genero.csv`).
- **¿Por qué no se nota más el historial si H1 decía que era lo más fuerte?** Cuando existe, ayuda mucho: la mejora sobre la cohorte previa es −0.019 con historial y −0.007 sin él. Pero el 63 % de los juegos de prueba no tiene historial, y en la importancia por permutación el desarrollador queda en quinto lugar, así que H1 queda no respaldada (`09_errores_por_historial.csv`, `08_contraste_hipotesis.csv`).
