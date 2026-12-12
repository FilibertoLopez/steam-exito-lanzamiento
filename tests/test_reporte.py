"""Pruebas del ensamble del reporte (S3-08).

Responsable: Alejandra. Issue #63.
Usan textos Markdown pequeños escritos aquí; no leen docs/ ni el parquet.
"""

from steam_exito.reporte import (
    ESTRUCTURA_REPORTE,
    ajustarRutasImagenes,
    encontrarDefiniciones,
    ensamblarReporte,
    extraerSeccion,
    insertarImagenesFaltantes,
    limpiarSintaxis,
    numerarEncabezados,
    renumerarReferencias,
    reubicarEncabezados,
    separarFrontMatter,
)

DOC_A = """---
titulo: Planteamiento
---

# Planteamiento del problema

> [!note] Notas del borrador (borrar antes de entregar)
> Algo.

## 3. Introducción

Texto de intro, ver la Tabla 3.1.

**Tabla 3.1.** Juegos por año.

| a | b |
| --- | --- |
| 1 | 2 |

### 3.1 Mercado

```python
# esto no es un encabezado
```

## 4. Formulación

Como en la Tabla 3.1 y las Tablas 3.1 y 4.1.

**Tabla 4.1.** Hipótesis.

## Referencias

Nada.
"""

DOC_B = """# Resultados finales

## Desempeño

**Tabla 8.1.** Regresión en prueba (fuente: `09_resultados_prueba.csv`).

**Figura 8.1.** RMSE por subgrupo (`reports/figures/09_errores_subgrupos.png`).

La Figura 8.1 y la Tabla 8.1 resumen todo; la Tabla 3.1 viene de otro archivo.

**Figura 8.2.** Sin imagen (`09_calibracion.csv`).
"""


def estructuraMini():
    """Estructura reducida con portada, resumen, dos secciones y referencias."""
    return [
        {"numero": 1, "titulo": "Portada", "tipo": "portada", "fuentes": []},
        {"numero": 2, "titulo": "Resumen ejecutivo", "numerada": False,
         "fuentes": [{"archivo": "docs/00-resumen.md"}]},
        {"numero": 3, "titulo": "Introducción",
         "fuentes": [{"archivo": "docs/a.md", "seccion": "3"}]},
        {"numero": 4, "titulo": "Formulación",
         "fuentes": [{"archivo": "docs/a.md", "seccion": "4"}]},
        {"numero": 10, "titulo": "Resultados",
         "fuentes": [{"archivo": "docs/b.md", "subtitulo": "Prueba"}]},
        {"numero": 14, "titulo": "Referencias", "tipo": "referencias", "fuentes": []},
    ]


def testEstructuraTieneLasQuinceSecciones():
    numeros = [s["numero"] for s in ESTRUCTURA_REPORTE]
    assert numeros == list(range(1, 16))
    assert all("titulo" in s for s in ESTRUCTURA_REPORTE)


def testSepararFrontMatter():
    meta, cuerpo = separarFrontMatter(DOC_A)
    assert "titulo: Planteamiento" in meta
    assert cuerpo.lstrip().startswith("# Planteamiento")
    assert separarFrontMatter("# Sin yaml\n") == ("", "# Sin yaml\n")


def testExtraerSeccionPorNumeroExacto():
    _, cuerpo = separarFrontMatter(DOC_A)
    parte = extraerSeccion(cuerpo, "3")
    assert parte.startswith("## 3. Introducción")
    assert "### 3.1 Mercado" in parte
    assert "Formulación" not in parte
    # «3» no debe confundirse con «3.1»
    assert extraerSeccion(cuerpo, "3.1").startswith("### 3.1 Mercado")
    assert extraerSeccion(cuerpo, "7") is None


def testExtraerSeccionPorTexto():
    _, cuerpo = separarFrontMatter(DOC_A)
    assert extraerSeccion(cuerpo, "referencias").strip().endswith("Nada.")


def testReubicarEncabezadosQuitaTituloYNumeros():
    parte = extraerSeccion(separarFrontMatter(DOC_A)[1], "3")
    texto, titulo = reubicarEncabezados(parte, 2)
    assert titulo == "Introducción"
    assert "## Mercado" in texto
    assert "# esto no es un encabezado" in texto  # dentro de código no se toca


def testNumerarEncabezadosContinuaLaSubseccion():
    texto, ultima = numerarEncabezados("## A\n### B\n## C", 10, inicioSubseccion=2)
    assert texto.split("\n") == ["## 10.3 A", "### 10.3.1 B", "## 10.4 C"]
    assert ultima == 4


def testLimpiarSintaxisObsidianYEnlaces():
    texto, borradores = limpiarSintaxis(
        "> [!warning] Ojo\nVer [[02-diccionario|el diccionario]], [doc](01-a.md), "
        "[ancla](#seccion) y [web](https://steam.com).")
    assert borradores == 0
    assert "> **Ojo.**" in texto
    assert "el diccionario" in texto and "[[" not in texto
    assert "doc," in texto and "ancla y" in texto
    assert "[web](https://steam.com)" in texto
    _, borradores = limpiarSintaxis(DOC_A)
    assert borradores == 1


def testAjustarRutasImagenes():
    texto, usadas = ajustarRutasImagenes(
        "![Figura 1](../reports/figures/a.png)", "docs", "reports/conclusiones/_build")
    assert usadas == ["reports/figures/a.png"]
    assert "](../../figures/a.png)" in texto


def testEncontrarDefinicionesNoConfundeReferencias():
    defs = encontrarDefiniciones(DOC_B)
    assert [(d["tipo"], d["etiqueta"]) for d in defs] == [
        ("Tabla", "8.1"), ("Figura", "8.1"), ("Figura", "8.2")]
    assert defs[0]["descripcion"] == "Regresión en prueba"
    assert defs[1]["descripcion"] == "RMSE por subgrupo"


def testInsertarImagenesFaltantes():
    texto, insertadas, sinImagen = insertarImagenesFaltantes(DOC_B, "reports/conclusiones/_build")
    assert insertadas == ["reports/figures/09_errores_subgrupos.png"]
    assert "![](../../figures/09_errores_subgrupos.png)" in texto
    assert sinImagen == ["8.2"]


def testRenumerarReferenciasLocalGlobalYSinResolver():
    texto, sinResolver = renumerarReferencias(
        "Ver la Tabla 8.1, las Tablas 8.1 y 3.1, la figura 8.1 y la Tabla 9.9.",
        {("Tabla", "8.1"): 22, ("Figura", "8.1"): 26},
        {("Tabla", "3.1"): 1})
    assert texto == "Ver la Tabla 22, las Tablas 22 y 1, la figura 26 y la Tabla 9.9."
    assert sinResolver == ["Tabla 9.9"]


def testEnsamblarReporte():
    textos = {"docs/a.md": DOC_A, "docs/b.md": DOC_B}
    r = ensamblarReporte(estructuraMini(), textos, "reports/conclusiones/_build")
    md = r["markdown"]
    # secciones numeradas, resumen sin número y referencias de citeproc
    assert "# 3. Introducción" in md and "## 3.1 Mercado" in md
    assert "# 4. Formulación" in md
    assert "# 10. Resultados" in md and "## 10.1 Prueba" in md and "### 10.1.1 Desempeño" in md
    assert "# Resumen ejecutivo {.unnumbered}" in md
    assert "::: {#refs}" in md
    # numeración global y consecutiva: 3.1 -> 1, 4.1 -> 2, 8.1 -> 3
    assert "**Tabla 1.** Juegos por año" in md
    assert "**Tabla 2.** Hipótesis" in md
    assert "**Tabla 3.** Regresión en prueba" in md
    assert "**Figura 1.** RMSE por subgrupo" in md
    assert "Como en la Tabla 1 y las Tablas 1 y 2." in md
    assert "la Tabla 1 viene de otro archivo" in md  # se resolvió con el mapa global
    # la parte «Referencias» del archivo fuente no entra
    assert "Nada." not in md
    # índices de tablas y figuras
    assert "- Tabla 3. Regresión en prueba (§10)" in md
    # la nota de borrador está fuera de §3 y §4, así que no entra
    assert "Notas del borrador" not in md
    # avisos: resumen faltante y figura sin imagen
    avisos = "\n".join(r["avisos"])
    assert "falta el archivo docs/00-resumen.md" in avisos
    assert "Figura 8.2 sin imagen" in avisos
    assert "reports/figures/09_errores_subgrupos.png" in r["imagenes"]


def testEnsamblarAvisaSeccionQueNoExiste():
    estructura = [{"numero": 8, "titulo": "Metodología",
                   "fuentes": [{"archivo": "docs/a.md", "seccion": "8"}]}]
    r = ensamblarReporte(estructura, {"docs/a.md": DOC_A}, "reports/conclusiones/_build")
    assert "[PENDIENTE" in r["markdown"]
    assert any("no se encontró «8»" in a for a in r["avisos"])
