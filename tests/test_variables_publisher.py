"""Pruebas de S1-08"""
import numpy as np
import pandas as pd
from steam_exito.variables_desarrollador import variablesPublisher
from tests.datos_mini import crearDfMini


def datos():
    return pd.DataFrame([
        dict(app_id=1, developers='["Estudio A"]', publishers='["Pub X"]', release_date='2020-01-01', positive=80, negative=20),
        dict(app_id=2, developers='["Estudio B"]', publishers='["Pub X"]', release_date='2020-01-01', positive=60, negative=40),
        dict(app_id=3, developers='["Estudio C"]', publishers='["Pub X"]', release_date='2020-06-01', positive=100, negative=0),
        dict(app_id=4, developers='["Pub X"]', publishers='["Pub X", "Pub Y"]', release_date='2021-07-01', positive=70, negative=30),
        dict(app_id=5, developers='["Estudio D"]', publishers='["Pub Y"]', release_date='2022-12-01', positive=30, negative=70),
        dict(app_id=6, developers='["Estudio E"]', publishers='[]', release_date='2023-01-01', positive=50, negative=50),
        dict(app_id=7, developers='["Estudio F"]', publishers='["Pub X"]', release_date='2025-01-01', positive=50, negative=50),
    ])


def test_contrato_autopublicacion_y_cuentas():
    entrada=datos()
    antes=entrada.copy(deep=True)
    out=variablesPublisher(entrada, mesesMinimos=12, umbralResenas=50)
    assert out.index.name=='app_id'
    assert out.index.is_unique and len(out)==len(entrada)
    assert all(c.startswith('pub_') for c in out.columns)
    assert out.loc[4,'pub_es_autopublicado']
    assert not out.loc[1,'pub_es_autopublicado']
    assert out.loc[4,'pub_n_previos']==3
    assert out.loc[4,'pub_n_publicados_previos']==3
    assert out.loc[4,'pub_n_previos_maduros']==3
    assert np.isclose(out.loc[4,'pub_pct_pos_previo'],.8)
    assert bool(out.loc[6,'pub_sin_historial'])
    pd.testing.assert_frame_equal(entrada,antes)


def test_futuro_no_altera_pasado():
    a=datos()
    x=variablesPublisher(a).loc[4]
    a.loc[a.app_id==7,['positive','negative']]=[0,5000]
    y=variablesPublisher(a).loc[4]
    pd.testing.assert_series_equal(x,y)


def test_mismo_dia_no_cuenta():
    out=variablesPublisher(datos(),mesesMinimos=0,umbralResenas=50)
    assert out.loc[1,'pub_n_previos']==0
    assert out.loc[2,'pub_n_previos']==0


def test_no_maduro_y_umbral():
    out=variablesPublisher(datos(),mesesMinimos=12,umbralResenas=150)
    assert out.loc[3,'pub_n_previos']==2
    assert out.loc[3,'pub_n_previos_maduros']==0
    assert bool(out.loc[3,'pub_sin_historial'])
    assert pd.isna(out.loc[3,'pub_pct_pos_previo'])


def test_multiples_publishers_y_nombre_normalizado():
    df=datos()
    df.loc[df.app_id==4,'developers']='["pub y"]'
    out=variablesPublisher(df)
    assert out.loc[4,'pub_es_autopublicado']
    assert out.loc[5,'pub_n_previos']==1


def test_union_de_publicaciones_previas_sin_duplicar_colaboraciones():
    # Pub X publicó los juegos 1, 2 y 3; Pub Y publicó 2, 3 y 4.
    # Para el juego 5, el máximo individual es 3, pero la unión es 4.
    df = pd.DataFrame([
        dict(app_id=1, developers='["A"]', publishers='["Pub X"]', release_date='2020-01-01', positive=80, negative=20),
        dict(app_id=2, developers='["B"]', publishers='["Pub X", "Pub Y"]', release_date='2020-02-01', positive=80, negative=20),
        dict(app_id=3, developers='["C"]', publishers='["Pub X", "Pub Y"]', release_date='2020-03-01', positive=80, negative=20),
        dict(app_id=4, developers='["D"]', publishers='["Pub Y"]', release_date='2020-04-01', positive=80, negative=20),
        dict(app_id=5, developers='["E"]', publishers='["Pub X", "Pub Y"]', release_date='2022-01-01', positive=80, negative=20),
        dict(app_id=6, developers='["F"]', publishers='["Pub X"]', release_date='2022-01-01', positive=80, negative=20),
        dict(app_id=7, developers='["G"]', publishers='["Pub X", "Pub Y"]', release_date='2023-01-01', positive=80, negative=20),
    ])
    original = df.copy(deep=True)
    resultado = variablesPublisher(df)
    assert resultado.loc[5, "pub_n_previos"] == 3
    assert resultado.loc[5, "pub_n_publicados_previos"] == 4
    # El juego 6 sale el mismo día que 5: no cuenta para 5.
    assert resultado.loc[5, "pub_n_publicados_previos"] == 4
    # Para un único publisher ambos conteos coinciden.
    assert resultado.loc[6, "pub_n_previos"] == resultado.loc[6, "pub_n_publicados_previos"]
    # La unión de 7 incluye los juegos 1-6 sin duplicar 2 y 3.
    assert resultado.loc[7, "pub_n_publicados_previos"] == 6
    pd.testing.assert_frame_equal(df, original)


def test_recepcion_y_conteo_maduro_sin_duplicar_por_app_id():
    # Juego 2 pertenece a los dos publishers y debe entrar solo una vez.
    df = pd.DataFrame([
        dict(app_id=1, developers='["A"]', publishers='["Pub X"]',
             release_date='2020-01-01', positive=80, negative=20),
        dict(app_id=2, developers='["B"]', publishers='["Pub X", "Pub Y"]',
             release_date='2020-02-01', positive=90, negative=10),
        dict(app_id=3, developers='["C"]', publishers='["Pub Y"]',
             release_date='2020-03-01', positive=70, negative=30),
        dict(app_id=4, developers='["D"]', publishers='["Pub X", "Pub Y"]',
             release_date='2022-01-01', positive=60, negative=40),
    ])
    resultado = variablesPublisher(df, mesesMinimos=12, umbralResenas=50)
    assert resultado.loc[4, "pub_n_previos"] == 2
    assert resultado.loc[4, "pub_n_publicados_previos"] == 3
    assert resultado.loc[4, "pub_n_previos_maduros"] == 3
    assert np.isclose(resultado.loc[4, "pub_pct_pos_previo"], .80)
    assert not resultado.loc[4, "pub_sin_historial"]


def test_multipublisher_madurez_y_umbral_se_aplican_antes_de_deduplicar():
    df = pd.DataFrame([
        dict(app_id=1, developers='["A"]', publishers='["X", "Y"]',
             release_date='2020-01-01', positive=90, negative=10),
        dict(app_id=2, developers='["B"]', publishers='["X", "Y"]',
             release_date='2021-06-01', positive=20, negative=0),
        dict(app_id=3, developers='["C"]', publishers='["X", "Y"]',
             release_date='2022-01-01', positive=60, negative=40),
    ])
    out = variablesPublisher(df, mesesMinimos=12, umbralResenas=50)
    assert out.loc[3, "pub_n_publicados_previos"] == 2
    assert out.loc[3, "pub_n_previos_maduros"] == 1
    assert np.isclose(out.loc[3, "pub_pct_pos_previo"], .9)

def test_publisher_con_datos_mini():
    """Valida el historial de publishers con los datos comunes del equipo."""
    df = crearDfMini()

    resultado = variablesPublisher(
        df,
        mesesMinimos=12,
        umbralResenas=50
    )

    # Juego 3: publicado por Estudio A.
    # Tiene dos publicaciones anteriores maduras: juegos 1 y 2.
    assert resultado.loc[3, "pub_n_previos"] == 2
    assert resultado.loc[3, "pub_n_previos_maduros"] == 2
    assert np.isclose(resultado.loc[3, "pub_pct_pos_previo"], 0.85)
    assert not bool(resultado.loc[3, "pub_sin_historial"])
    assert bool(resultado.loc[3, "pub_es_autopublicado"])

    # Juego 5: publicado por Pub X.
    # Su antecedente es el juego 4, lanzado en mayo de 2020.
    assert resultado.loc[5, "pub_n_previos"] == 1
    assert resultado.loc[5, "pub_n_previos_maduros"] == 1
    assert resultado.loc[5, "pub_n_publicados_previos"] == 1
    assert np.isclose(resultado.loc[5, "pub_pct_pos_previo"], 0.80)
    assert not bool(resultado.loc[5, "pub_sin_historial"])