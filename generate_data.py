# generación de datos de prueba

import pandas as pd
import numpy as np
from pathlib import Path

np.random.seed(7)

n = 1200

PAISES   = ["España", "Alemania", "Francia", "Italia", "Polonia", "Países Bajos"]
SEGMENTOS = ["Enterprise", "SMB", "Startup", "Government"]
ESTADOS  = ["Active", "Churned", "Trial", "Suspended"]

df = pd.DataFrame({
    "customer_id":  [f"CUS{str(i).zfill(5)}" for i in range(1, n + 1)],
    "empresa":      [f"Empresa {i}" for i in range(1, n + 1)],
    "pais":         np.random.choice(PAISES, n),
    "segmento":     np.random.choice(SEGMENTOS, n),
    "estado":       np.random.choice(ESTADOS, n, p=[0.6, 0.2, 0.15, 0.05]),
    "mrr":          np.round(np.random.exponential(500, n), 2),
    "empleados":    np.random.randint(1, 5000, n),
    "fecha_alta":   pd.date_range("2020-01-01", periods=n, freq="12h").strftime("%Y-%m-%d"),
    "ultimo_login": pd.date_range("2023-01-01", periods=n, freq="6h").strftime("%Y-%m-%d"),
    "nps":          np.random.randint(0, 11, n).astype(float),
    "email":        [f"contacto{i}@empresa{i}.com" for i in range(1, n + 1)],
})

# inyectar problemas de calidad reales
idx_nulos = np.random.choice(n, 90, replace=False)
df.loc[idx_nulos[:30], "mrr"]       = np.nan
df.loc[idx_nulos[30:60], "pais"]    = np.nan
df.loc[idx_nulos[60:], "nps"]       = np.nan

idx_dup = np.random.choice(n, 25, replace=False)
df = pd.concat([df, df.iloc[idx_dup]], ignore_index=True)

idx_outlier = np.random.choice(len(df), 15, replace=False)
df.loc[idx_outlier, "mrr"] = np.random.choice([0, 99999, -50, 150000], 15)

idx_fecha = np.random.choice(len(df), 40, replace=False)
df.loc[idx_fecha, "fecha_alta"] = pd.to_datetime(
    df.loc[idx_fecha, "fecha_alta"]).dt.strftime("%d/%m/%Y")

idx_email = np.random.choice(len(df), 20, replace=False)
df.loc[idx_email, "email"] = df.loc[idx_email, "email"].str.replace("@", "")

idx_casing = np.random.choice(len(df), 30, replace=False)
df.loc[idx_casing, "segmento"] = df.loc[idx_casing, "segmento"].str.lower()

idx_futuro = np.random.choice(len(df), 10, replace=False)
df.loc[idx_futuro, "fecha_alta"] = "2027-01-01"

idx_neg = np.random.choice(len(df), 8, replace=False)
df.loc[idx_neg, "empleados"] = -1

Path("data").mkdir(exist_ok=True)
df.to_csv("data/customers_raw.csv", index=False)
print(f"CSV generado: {len(df)} filas → data/customers_raw.csv")
