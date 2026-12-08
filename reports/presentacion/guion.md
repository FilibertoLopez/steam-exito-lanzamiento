---
titulo: Guion de la presentación final (S3-13)
ubicacion: reports/presentacion/guion.md
presentacion: reports/presentacion/presentacion.pptx
fecha: 2026-12-15
duracion: 15 min de exposición + 5 min de preguntas
estado: plantilla (bloques 1, 2 y 7 en borrador; 3 a 6 como marcadores)
actualizado: 2026-12-08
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
| 5 Evaluación y resultados | 9 (2–3 diapositivas) | Alejandra | 3:00 | 12:15 | S3-16 |
| 6 Hallazgos e interpretación | 10 (1–2 diapositivas) | Luis | 1:15 | 13:30 | S3-14 |
| 7 Conclusiones y recomendaciones | 11–12 | Filiberto | 1:30 | 15:00 | S3-13 |

> [!note] Ajuste de tiempos
> El plan da 2 min al contexto, 1 a objetivos y 1.5 a hallazgos (15.5 min en total). Para quedar en 15 min, la portada y el resumen salen del tiempo del bloque 1 y el bloque 6 queda en 1:15. Confirmar en el ensayo (S3-17).

## Guion por diapositiva

### 1. Portada · Filiberto · 0:15

Presentar al equipo y la pregunta: con lo que se sabe antes de lanzar un juego, ¿qué tanto podemos anticipar su recepción?

### 2. Resumen ejecutivo · Filiberto · 0:30

Dar la respuesta completa antes del detalle: el mercado está saturado, el modelo usa solo datos previos al lanzamiento y, en validación, supera a la media de la cohorte previa (RMSE 0.124 contra 0.136, cifras provisionales).

- [PENDIENTE S2-07] Resultado en prueba.
- [PENDIENTE S2-08] Los dos o tres factores con más peso.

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

### 9. Bloque 5 · Alejandra · 3:00

[PENDIENTE S3-16] Tabla final en prueba con intervalos de confianza y calibración o errores por subgrupo. Cifras de `reports/metrics/09_*`; depende de S2-07.

### 10. Bloque 6 · Luis · 1:15

[PENDIENTE S3-14] Factores con más peso (importancia por permutación) y estado de H1 a H6. Depende de S2-08.

Transición: «Filiberto cierra con lo que esto significa para quien invierte».

### 11. Recomendaciones · Filiberto · 1:00

Tres recomendaciones al evaluar un proyecto. Aclarar que son asociaciones, no causas.

- Historial del estudio: la señal más fuerte (Spearman 0.475), aunque solo el 33 % de los juegos tiene historial.
- Cuidado de la ficha: logros (+0.044), Mac (+0.052) y Linux (+0.053) frente a la media del año.
- Precio medio: de 5 a 20 USD, +0.012 a +0.016; de 40 USD o más, −0.027.

[PENDIENTE S2-06 y S2-08] Las cifras son evidencia preliminar del EDA con toda la muestra (`docs/01-planteamiento.md`, Tabla 4.2). Reemplazarlas por la importancia por permutación en prueba y la ablación del historial.

### 12. Siguientes pasos · Filiberto · 0:30

Es una primera versión útil para filtrar proyectos (D-031). Mejora con wishlists y seguidores, con la validación en lanzamientos de 2025 y con un piloto en proyectos en desarrollo. Abrir la ronda de preguntas.

## Pendientes de la plantilla

- [ ] Cifras de prueba en las diapositivas 2 y 11 (S2-07).
- [ ] Factores principales y recomendaciones definitivas (S2-08, S2-06).
- [ ] Fechas de los siguientes pasos de la diapositiva 12.
- [ ] Ensamblar los bloques 3 a 6 el domingo 13 y revisar que las cifras coincidan con el reporte.
- [ ] Ensayo cronometrado: total ≤ 15 min (S3-17).
