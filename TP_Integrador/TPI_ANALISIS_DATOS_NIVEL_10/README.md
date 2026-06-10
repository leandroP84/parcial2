# TPI - Introducción al Análisis de Datos

## Contenido
- data/raw/student_performance_base_ampliado.csv
- data/raw/dataset_sucio_estudiantes.csv
- data/processed/dataset_limpio_estudiantes.csv
- src/etl.py
- notebooks/TPI_Analisis_Datos_Completo.ipynb
- app.py
- reportes/Informe_Gestion_TPI.pdf

## Cómo ejecutar
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Resumen de calidad
- Filas dataset sucio: 7850
- Filas dataset limpio: 7538
- Duplicados en sucio: 0
- Duplicados luego del ETL: 2
- Nulos en sucio: 2214
- Nulos luego del ETL: 0
