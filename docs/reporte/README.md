---
titulo: Formato y ensamble del reporte final (A-013)
ubicacion: docs/reporte/README.md
responsable: Alejandra (S3-08, issue #63)
actualizado: 2026-12-12
---

# Formato y ensamble del reporte final (A-013)

El reporte se escribe en los archivos de `docs/` de siempre y se arma con un solo comando. Nadie edita el PDF ni el Word a mano.

```bash
pip install -r requirements-reporte.txt      # una vez, dentro del .venv (pandoc y Typst por pip, sin LaTeX)
python scripts/armar_reporte.py              # -> reports/conclusiones/reporte_final.pdf y .docx
python scripts/armar_reporte.py --estricto   # el domingo: falla si queda cualquier pendiente
```

## Qué archivo va en cada sección

La estructura de las 15 secciones (lineamientos §4.1.1) está en `ESTRUCTURA_REPORTE`, en `src/steam_exito/reporte.py`:

| § | Sección | Archivo (parte) | Responsable |
| --- | --- | --- | --- |
| 1 | Portada | `docs/reporte/metadatos.yaml` | Luis (S3-07) |
| 2 | Resumen ejecutivo | `docs/00-resumen.md` (nuevo) | Luis (S3-07) |
| 3 | Introducción | `docs/01-planteamiento.md` (`## 3.`) | Filiberto (S3-06) |
| 4 | Formulación y objetivos | `docs/01-planteamiento.md` (`## 4.`) | Filiberto (S3-06) |
| 5 | Fuentes de datos | `docs/02-diccionario-datos.md` (`## 5.`) | Luis |
| 6 | Análisis exploratorio | `docs/06-analisis-exploratorio-reporte.md` | Diana |
| 7 | Preparación e ingeniería de variables | `docs/05-ingenieria-variables.md` | Alejandra |
| 8 | Metodología y modelos | `docs/07b-modelos-lineales-y-ajuste.md` (`# 8.`) | Filiberto (S3-01) |
| 9 | Evaluación y validación | `docs/07-exploracion-modelos.md` | Luis (S3-02) |
| 10 | Resultados | 07b (`# 10.`) · `06-seleccion-variables.md` · `08-evaluacion-interpretacion.md` | Filiberto, Diana, Alejandra |
| 11 | Interpretación y discusión | `docs/08b-interpretacion.md` | Luis (S3-03) |
| 12 | Conclusiones y recomendaciones | `docs/09-conclusiones.md` | Filiberto (S3-06) |
| 13 | Limitaciones y extensiones | `docs/09b-limitaciones.md` (nuevo) | Diana (S3-04) |
| 14 | Referencias | `references/referencias.bib` (automático) | Luis (S3-07) |
| 15 | Anexos | 07b (`# Anexo técnico`) · `07d-clasificacion.md` · `docs/10-anexos.md` (nuevo) | Luis (S3-07) |

Si falta un archivo o la parte indicada, el PDF muestra `[PENDIENTE: …]` en su lugar y el script lo avisa.

## Reglas para escribir

1. **Encabezados.** Los números de sección los pone el script: `## 7.1 Limpieza` y `## Limpieza` dan lo mismo. El título principal del archivo (`# …`) se reemplaza por el de la tabla de arriba. Solo se numeran tres niveles (10, 10.1 y 10.1.1).
2. **Tablas.** El título va en negritas, en el párrafo anterior a la tabla, y la fuente se cita en el título: `` **Tabla 8.1.** Regresión en prueba (fuente: `09_resultados_prueba.csv`). ``
3. **Figuras.** `![Figura 8.1. Título](../reports/figures/09_x.png)`, o bien el título en negritas con la ruta del `.png`: `` **Figura 8.1.** Título (`reports/figures/09_x.png`). ``. En el segundo caso, el script inserta la imagen. Una figura sin `.png` genera un aviso.
4. **Numeración.** Sigan numerando como quieran dentro de su archivo (Tabla 8.1, 7b.3…). El script renumera todo de forma global (Tabla 1, 2, …) y corrige las referencias del texto («la Tabla 8.4», «las Tablas 8b.1 y 8b.2»). Si citan una tabla de **otro** archivo y su etiqueta se repite en dos archivos, el script avisa «referencia sin resolver»: en ese caso, cambien la etiqueta de una de las dos.
5. **Citas (APA 7).** `[@cox2014]` produce «(Cox, 2014)», y `@cox2014` produce «Cox (2014)». Las claves están en `references/referencias.bib`, y §14 se genera solo. Por ahora `metadatos.yaml` imprime **toda** la bibliografía (`nocite: @*`). Se quita cuando todos citen con `[@clave]`.
6. **Pendientes.** Marquen lo que falte con `[PENDIENTE: …]`. Con `--estricto`, el script falla mientras quede alguno, una nota `> [!note] … borrador` o `_Pendiente._`.
7. **Obsidian.** Los `[[enlaces]]`, los enlaces a otros `.md` y los *callouts* `> [!note]` se convierten a texto normal. Los enlaces web se conservan.
