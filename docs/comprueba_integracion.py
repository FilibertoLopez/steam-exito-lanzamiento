git fetch && git checkout filiberto/s1-14-integracion
git lfs pull
pip install -r requirements.txt && pip install -e .
python -c "import pandas; print(pandas._version_)"      # debe ser >= 3
python -m pytest -q                                        # esperado: ~154 pruebas en verde, sin saltarse test_pipeline_congelado
Measure-Command { python -m steam_exito.pipeline }         # "Pendientes: ninguno", ~1 min
python -c "import pandas as pd; t=pd.read_parquet('data/processed/steam_modelo.parquet'); p=pd.read_parquet('data/processed/particion.parquet'); print(t.shape, p['conjunto'].value_counts().to_dict())"
cd notebooks && jupyter nbconvert --to notebook --execute 03_limpieza.ipynb 04_ingenieria_variables.ipynb