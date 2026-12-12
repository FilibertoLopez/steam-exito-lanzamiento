---
titulo: Guion de la presentación final (S3-13)
ubicacion: reports/presentacion/guion.md
presentacion: reports/presentacion/presentacion.pptx
fecha: 2026-12-15
duracion: 15 min de exposición + 5 min de preguntas
estado: plantilla (bloques 1, 2, 5 y 7 en borrador; 3, 4 y 6 como marcadores)
actualizado: 2026-12-12
---

# Guion de la presentación final

Presentación ejecutiva para posibles inversionistas (lineamientos §4.3). Exponen los cuatro integrantes; cada bloque toma el tiempo del reparto de `docs/equipo/sprint-3-tareas.md` §4.

## Reparto de tiempo

| Bloque | Diapositivas | Expone | Tiempo | Acumulado | Tarea |
| --- | --- | --- | ---: | ---: | --- |
| Portada y resumen ejecutivo | 1–2 | Filiberto | 0:45 | 0:45 | S3-13 |
| 1 Contexto y relevancia | 3–5 | Filiberto | 1:30 | 2:15 | S3-13 |
| 2 Objetivos | 6 | Filiberto | 1:00 | 3:15 | S3-13 |
| 3 Datos y metodología | 7 (2–3 diapositivas) | Luis | 3:00 | 6:15 | S3-14 |
| 4 Modelos desarrollados (incluye ablación) | 8 (2–3 diapositivas) | Diana | 3:00 | 9:15 | S3-15 |
| 5 Evaluación y resultados | 9–11 | Alejandra | 3:00 | 12:15 | S3-16 |
| 6 Hallazgos e interpretación | 12 (1–2 diapositivas) | Luis | 1:15 | 13:30 | S3-14 |
| 7 Conclusiones y recomendaciones | 13–14 | Filiberto | 1:30 | 15:00 | S3-13 |

**Ajuste de tiempos.** El plan da 2 min al contexto, 1 a objetivos y 1.5 a hallazgos, y así suma 15.5 min. Para quedar en 15, la portada y el resumen salen del tiempo del bloque 1 y el bloque 6 queda en 1:15. El ensayo del lunes 14 (S3-17) comprueba la duración total.

## Cómo entregar los bloques 3, 4 y 6

- **Cuándo:** el domingo 13 a primera hora, para integrarlos ese mismo día (`sprint-3-tareas.md`, S3-14 y S3-15).
- **Dónde:** cada quien en su propio archivo, `reports/presentacion/bloques/bloque-3-6-luis.pptx` y `bloque-4-diana.pptx`, en su rama y con su PR. El bloque 5 (S3-16) ya está integrado en las diapositivas 9 a 11. El `.pptx` va por Git LFS y no se puede fusionar, así que nadie edita `presentacion.pptx`; Filiberto copia las diapositivas al ensamblar.
- **Cómo:** partir de una copia de `presentacion.pptx` y reemplazar la diapositiva marcador de su bloque. Conservar el kicker (`BLOQUE n · TEMA · NOMBRE · MIN`), un título con el mensaje completo de la diapositiva, sin punto final, y la nota y la fuente al pie con el archivo de `reports/metrics/`. Texto de al menos 14 puntos.
- **Cifras:** las mismas del reporte. La diapositiva 2 ya cita RMSE 0.124 contra 0.136 en prueba, y la 13 usa los contrastes de `08_anclas.csv`.
- **Preguntas probables:** cinco por bloque en `reports/presentacion/preguntas.md`, con el mismo formato que las del bloque 5 (S3-14 y S3-15).

## Guion por diapositiva

### 1. Portada · Filiberto · 0:15

Presentar al equipo y la pregunta: con lo que se sabe antes de lanzar un juego, ¿qué tanto podemos anticipar su recepción?

### 2. Resumen ejecutivo · Filiberto · 0:30

Dar la respuesta completa antes del detalle: el mercado está saturado, el modelo usa solo datos previos al lanzamiento y supera a la media de la cohorte previa en juegos que no vio.

- **Prueba (S2-07):** 4,299 juegos lanzados de ago 2023 a dic 2024. RMSE 0.1244 contra 0.1357 de la media de la cohorte previa; diferencia −0.0113, IC de 95 % de −0.0136 a −0.0093 con bootstrap por desarrollador. Se rechaza la hipótesis nula general (`09_contraste_h0.csv`).
- **Factores (S2-08):** categorías y géneros son los grupos con más importancia por permutación (`08_importancia_grupos.csv`); Steam Cloud y control completo suman, Early Access resta (`08_anclas.csv`).

### 3. Saturación del mercado · Filiberto · 0:50

En 2015 salieron 2,461 juegos y el 77 % llegó a 50 reseñas; en 2024 salieron 19,748 y solo el 16 %. La atención de los jugadores no crece al ritmo de la oferta, así que elegir bien qué financiar importa más que antes.

Fuente: `reports/metrics/02_eda_juegos_por_anio.csv`.

### 4. La decisión se toma antes de las señales · Filiberto · 0:25

Quien financia un juego decide precio, géneros, idiomas y plataformas sin reseñas ni ventas. El modelo solo usa lo que existe antes del lanzamiento; reseñas, propietarios, tiempo de juego, jugadores simultáneos y Metacritic se excluyen como predictores (D-012).

### 5. Tres usos para el inversionista · Filiberto · 0:15

Evaluar un proyecto antes de financiarlo, priorizar funciones durante el desarrollo y fijar expectativas realistas para el lanzamiento.

### 6. Objetivos y definición de éxito · Filiberto · 1:00

- Pregunta: qué factores previos al lanzamiento se asocian con una mejor recepción que la de su cohorte.
- Éxito: proporción de reseñas positivas; secundario, estar en el cuartil superior del año.
- Muestra: 28,708 juegos lanzados hasta 2024 con al menos 50 reseñas.
- Evaluación: partición temporal 70/15/15; se prueba con juegos posteriores a los de entrenamiento, como un lanzamiento real.

Transición: «Luis les explica de dónde salen estos 28,708 juegos y qué variables usamos».

### 7. Bloque 3 · Luis · 3:00

[PENDIENTE S3-14] Embudo de filas (151,023 → 28,708), bloques de variables y línea de tiempo de la partición. Explicar la ausencia de fuga en menos de 30 segundos.

### 8. Bloque 4 · Diana · 3:00

[PENDIENTE S3-15] Tabla comparativa de modelos frente a los baselines y figura de ablación por grupo (Pre\* e historial). Depende de S2-05 y S2-06.

### 9. Resultado en prueba · Alejandra · 1:10

Estas cifras salen de la única vez que se abrió la prueba: 4,299 juegos lanzados después de todo lo que vio el modelo. RMSE 0.1244, unos 12 puntos de reseñas positivas. Supera a los tres baselines: media de entrenamiento (0.1504, 17 % menos error), media de la cohorte previa (0.1357, 8.3 % menos) y regresión lineal (0.1293, 3.8 % menos). Contra la cohorte previa, la comparación fijada de antemano, la diferencia es −0.0113 con IC de 95 % de −0.0136 a −0.0093 (bootstrap por desarrollador): se rechaza H0. El clasificador del cuartil superior tiene AUC 0.738; de cada 100 juegos que señala, 43 lo son, contra 26 al azar. Mejora clara, pero modesta en tamaño.

Fuente: `09_resultados_prueba.csv`, `09_contraste_h0.csv`, `09_resultados_prueba_clasificacion.csv`.

### 10. Errores por subgrupo · Alejandra · 0:55

El modelo gana a la cohorte previa en casi todos los subgrupos con al menos 100 juegos. La mejora es casi tres veces mayor cuando el estudio tiene historial (0.115 contra 0.134) que cuando no lo tiene (0.130 contra 0.137), pero el 63 % de los juegos de prueba no tiene historial. En precio gana más en los extremos (gratis y más de 40 USD). La excepción es Early Access (0.150 contra 0.147, sesgo +0.051): el juego cambia después del lanzamiento.

Fuente: `09_errores_por_historial.csv`, `09_errores_por_precio.csv`, `09_errores_por_genero.csv`.

### 11. Calibración y deriva · Alejandra · 0:55

Por deciles de la predicción, lo observado sube junto con lo predicho: el modelo ordena bien. Pero siempre queda por debajo (sesgo +0.024) y el sesgo crece por trimestre, de +0.018 a +0.033, porque la proporción positiva de Steam sube con el tiempo (0.764 en entrenamiento, 0.831 en prueba). Uso recomendado: comparar y ordenar proyectos, no prometer un porcentaje exacto. Recalibrar por cohorte queda como trabajo futuro.

Fuente: `09_calibracion.csv`, `09_errores_por_cohorte.csv`.

Transición: «Luis les cuenta qué factores explican estas predicciones».

### 12. Bloque 6 · Luis · 1:15

[PENDIENTE S3-14] Factores con más peso (importancia por permutación) y estado de H1 a H6. Depende de S2-08.

Transición: «Filiberto cierra con lo que esto significa para quien invierte».

### 13. Recomendaciones · Filiberto · 1:00

Tres recomendaciones al evaluar un proyecto, con la interpretación de S2-08 en prueba. Los contrastes son el cambio en la proporción positiva predicha con y sin la característica, en puntos porcentuales (`08_anclas.csv`).

- **Funciones de la plataforma:** categorías es el grupo con más importancia (ΔRMSE 0.0067) y H5 queda respaldada. Steam Cloud +1.9 puntos, control completo +1.4 y logros +0.8.
- **Género y acceso:** géneros es el segundo grupo (ΔRMSE 0.0053). Early Access −3.5 puntos y multijugador masivo −3.1; Casual +1.7. H2 queda no concluyente porque el subbloque de marketing no aporta por sí solo.
- **Historial como apoyo:** publisher (ΔRMSE 0.0036) pesa más que desarrollador (0.0019), y los dos quedan por debajo de categorías y géneros, así que H1 no se sostiene (`08_contraste_hipotesis.csv`).

Aclarar que son asociaciones, no causas. Si preguntan por el precio: como grupo es el de menor importancia (ΔRMSE 0.0007) y H3 queda no concluyente.

### 14. Siguientes pasos · Filiberto · 0:30

Es una primera versión útil para filtrar proyectos (D-031). Los plazos son horizontes propuestos por fase, contados desde el inicio de la siguiente versión, no fechas comprometidas:

| Paso | Quién | Horizonte |
| --- | --- | --- |
| Agregar listas de deseados y seguidores | Equipo | 0–3 meses |
| Validar con lanzamientos de 2025, cuando acumulen reseñas | Equipo | 3–6 meses |
| Probar el modelo en proyectos en desarrollo | Con estudios | 6–12 meses |

Abrir la ronda de preguntas.

## Pendientes de la plantilla

- [x] Cifras de prueba en la diapositiva 2 (S2-07, 2026-12-12).
- [x] Recomendaciones de la diapositiva 13 con la interpretación de S2-08 (2026-12-12).
- [x] Horizontes de los siguientes pasos en la diapositiva 14 (2026-12-12).
- [x] Bloque 5 en las diapositivas 9 a 11 (S3-16, 2026-12-12).
- [ ] Ensamblar los bloques 3, 4 y 6 el domingo 13 y revisar que las cifras coincidan con el reporte (Filiberto).
- [ ] Ensayo cronometrado: total ≤ 15 min (S3-17, lunes 14).
