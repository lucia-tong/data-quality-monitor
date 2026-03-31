# Data Quality Monitor

Un script en Python para escanear un dataset en busca de problemas de calidad y generar un reporte automático con métricas y gráficos.

## qué hace

* detecta valores nulos por columna y calcula el porcentaje
* encuentra filas duplicadas por id de cliente
* identifica outliers en columnas numéricas con el método IQR
* valida formatos de fecha, email y consistencia en variables categóricas
* puntúa la calidad del dataset en 5 dimensiones (0–100)
* saca 4 gráficos y exporta un excel con cada problema aislado en su pestaña

## estructura

```
data-quality-monitor/
├── run.py             # script principal
├── pipeline.py        # lógica del reporte y métricas
├── generate_data.py   # generación de datos de prueba
└── requirements.txt
```

## cómo ejecutarlo

```bash
pip install -r requirements.txt
python run.py
```

si no existe `data/customers_raw.csv` se genera automáticamente al ejecutar.

## métricas que calcula

* completitud: % de valores no nulos sobre el total
* unicidad: % de filas sin duplicado por customer_id
* validez: detección de outliers estadísticos en mrr (método iqr 3σ)
* formato fecha: filas con formato distinto a yyyy-mm-dd o fechas futuras
* formato email: filas que no pasan validación por expresión regular

## stack

python · pandas · numpy · matplotlib · openpyxl
