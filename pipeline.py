# lógica del reporte y métricas

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from pathlib import Path
from datetime import datetime
import re

OUTPUT_DIR = Path("outputs")
OUTPUT_DIR.mkdir(exist_ok=True)

COLORES = ["#1C2F5E", "#2C7BB6", "#4DAC26", "#F4A235", "#D7191C"]
NAVY, BLUE, VERDE, NARANJA, ROJO = COLORES


def cargar_datos():
    # cargar csv
    df = pd.read_csv("data/customers_raw.csv")
    print(f"  {len(df):,} filas cargadas")
    return df


def check_nulos(df):
    conteo = df.isnull().sum()
    pct    = (conteo / len(df) * 100).round(2)
    result = pd.DataFrame({"columna": conteo.index, "nulos": conteo.values, "pct": pct.values})
    return result[result["nulos"] > 0].sort_values("pct", ascending=False)


def check_duplicados(df):
    return df[df.duplicated(subset=["customer_id"], keep=False)]


def check_outliers(df, col="mrr"):
    q1, q3 = df[col].quantile([0.25, 0.75])
    iqr    = q3 - q1
    return df[(df[col] < q1 - 3 * iqr) | (df[col] > q3 + 3 * iqr)]


def check_fechas(df, col="fecha_alta"):
    patron_iso = r"^\d{4}-\d{2}-\d{2}$"
    mal_formato = df[~df[col].astype(str).str.match(patron_iso, na=False)]
    fechas_futuras = pd.DataFrame()
    try:
        parsed = pd.to_datetime(df[col], errors="coerce")
        fechas_futuras = df[parsed > datetime.now()]
    except Exception:
        pass
    return mal_formato, fechas_futuras


def check_emails(df, col="email"):
    patron = r"^[\w\.\+\-]+@[\w\-]+\.[a-zA-Z]{2,}$"
    return df[~df[col].astype(str).str.match(patron, na=False)]


def check_casing(df, col="segmento"):
    return df[df[col] != df[col].str.title()]


def check_negativos(df, col="empleados"):
    return df[df[col] < 0]


def calcular_score(df, issues):
    # calcular score de calidad por dimensión
    n = len(df)
    scores = {}
    scores["completitud"]  = max(0, round((1 - df.isnull().sum().sum() / (n * len(df.columns))) * 100, 1))
    scores["unicidad"]     = max(0, round((1 - issues["duplicados"] / n) * 100, 1))
    scores["validez mrr"]  = max(0, round((1 - issues["outliers"] / n * 2) * 100, 1))
    scores["formato fecha"]= max(0, round((1 - issues["fechas_mal"] / n * 2) * 100, 1))
    scores["formato email"]= max(0, round((1 - issues["emails_mal"] / n * 2) * 100, 1))
    scores["overall"]      = round(sum(scores.values()) / len(scores), 1)
    return scores


def grafico_nulos(nulos_df):
    if nulos_df.empty:
        return
    # graficar
    fig, ax = plt.subplots(figsize=(8, max(3, len(nulos_df) * 0.6)))
    colores = [ROJO if p > 10 else NARANJA if p > 5 else BLUE for p in nulos_df["pct"]]
    barras  = ax.barh(nulos_df["columna"], nulos_df["pct"], color=colores)
    ax.bar_label(barras, fmt="%.1f%%", padding=4, fontsize=9)
    ax.set_xlabel("% nulos")
    ax.set_title("Valores nulos por columna", fontweight="bold")
    ax.axvline(5,  color=NARANJA, linestyle="--", linewidth=1, label="umbral 5%")
    ax.axvline(10, color=ROJO,    linestyle="--", linewidth=1, label="umbral 10%")
    ax.legend(fontsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.invert_yaxis()
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "nulos.png", dpi=150)
    plt.close()
    print("  Gráfico guardado: nulos.png")


def grafico_scores(scores):
    # graficar scores por dimensión
    dims   = [k for k in scores if k != "overall"]
    vals   = [scores[k] for k in dims]
    colores= [VERDE if v >= 90 else NARANJA if v >= 75 else ROJO for v in vals]
    fig, ax = plt.subplots(figsize=(8, 4))
    barras  = ax.bar(dims, vals, color=colores, edgecolor="white", linewidth=1.5)
    ax.bar_label(barras, fmt="%.1f", padding=3, fontsize=10, fontweight="bold")
    ax.set_ylim(0, 110)
    ax.axhline(90, color=VERDE,   linestyle="--", linewidth=1, alpha=0.7, label="bueno (90)")
    ax.axhline(75, color=NARANJA, linestyle="--", linewidth=1, alpha=0.7, label="alerta (75)")
    ax.set_ylabel("Score (0–100)")
    ax.set_title(f"Calidad de datos por dimensión  |  Overall: {scores['overall']}/100", fontweight="bold")
    parches = [mpatches.Patch(color=VERDE, label="bueno"),
               mpatches.Patch(color=NARANJA, label="alerta"),
               mpatches.Patch(color=ROJO, label="crítico")]
    ax.legend(handles=parches, fontsize=8, loc="lower right")
    ax.spines[["top", "right"]].set_visible(False)
    plt.xticks(rotation=15, ha="right")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "scores.png", dpi=150)
    plt.close()
    print("  Gráfico guardado: scores.png")


def grafico_issues(issues):
    fig, ax = plt.subplots(figsize=(8, 4))
    colores = [ROJO if v > 30 else NARANJA if v > 10 else BLUE for v in issues.values()]
    barras  = ax.bar(issues.keys(), issues.values(), color=colores, edgecolor="white")
    ax.bar_label(barras, padding=3, fontsize=10)
    ax.set_ylabel("Filas afectadas")
    ax.set_title("Problemas detectados por tipo", fontweight="bold")
    ax.spines[["top", "right"]].set_visible(False)
    plt.xticks(rotation=15, ha="right")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "issues.png", dpi=150)
    plt.close()
    print("  Gráfico guardado: issues.png")


def grafico_distribucion_mrr(df):
    limpio = df[(df["mrr"] > 0) & (df["mrr"] < 5000)]["mrr"].dropna()
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.hist(limpio, bins=40, color=NAVY, alpha=0.75, edgecolor="white")
    ax.axvline(limpio.mean(),   color=NARANJA, linewidth=2, linestyle="--",
               label=f"media: ${limpio.mean():,.0f}")
    ax.axvline(limpio.median(), color=VERDE,   linewidth=2, linestyle="--",
               label=f"mediana: ${limpio.median():,.0f}")
    ax.set_xlabel("MRR (USD)")
    ax.set_ylabel("Frecuencia")
    ax.set_title("Distribución de MRR (sin outliers)", fontweight="bold")
    ax.legend(fontsize=9)
    ax.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "mrr_distribucion.png", dpi=150)
    plt.close()
    print("  Gráfico guardado: mrr_distribucion.png")


def exportar_excel(nulos, dupes, outliers, fechas_mal, emails_mal, casing, negativos, scores):
    path     = OUTPUT_DIR / "reporte_calidad.xlsx"
    score_df = pd.DataFrame(list(scores.items()), columns=["dimensión", "score"])
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        score_df.to_excel(writer,    sheet_name="scores",          index=False)
        nulos.to_excel(writer,       sheet_name="nulos",           index=False)
        dupes.to_excel(writer,       sheet_name="duplicados",      index=False)
        outliers.to_excel(writer,    sheet_name="outliers mrr",    index=False)
        fechas_mal.to_excel(writer,  sheet_name="fechas mal",      index=False)
        emails_mal.to_excel(writer,  sheet_name="emails mal",      index=False)
        casing.to_excel(writer,      sheet_name="casing",          index=False)
        negativos.to_excel(writer,   sheet_name="negativos",       index=False)
    print(f"  Excel exportado → {path}")


def main():
    print(f"\nData Quality Monitor — {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")

    # cargar datos
    print("Cargando datos...")
    df = cargar_datos()

    # limpiar
    print("Ejecutando checks...")
    nulos      = check_nulos(df)
    dupes      = check_duplicados(df)
    outliers   = check_outliers(df)
    fechas_mal, fechas_fut = check_fechas(df)
    emails_mal = check_emails(df)
    casing     = check_casing(df)
    negativos  = check_negativos(df)

    issues = {
        "nulos":        int(nulos["nulos"].sum()),
        "duplicados":   len(dupes),
        "outliers mrr": len(outliers),
        "fechas mal":   len(fechas_mal),
        "emails mal":   len(emails_mal),
        "casing":       len(casing),
        "negativos":    len(negativos),
    }

    scores = calcular_score(df, {
        "duplicados": len(dupes),
        "outliers":   len(outliers),
        "fechas_mal": len(fechas_mal),
        "emails_mal": len(emails_mal),
    })

    print("\nProblemas encontrados:")
    for k, v in issues.items():
        flag = "🔴" if v > 30 else "🟡" if v > 10 else "🟢"
        print(f"  {flag}  {k:<20} {v:>5} filas")

    print(f"\nScore overall: {scores['overall']}/100")
    for k, v in scores.items():
        barra = "█" * int(v / 10) + "░" * (10 - int(v / 10))
        print(f"  {k:<18} {barra}  {v}")

    # graficar
    print("\nGenerando gráficos...")
    grafico_nulos(nulos)
    grafico_scores(scores)
    grafico_issues(issues)
    grafico_distribucion_mrr(df)

    print("\nExportando Excel...")
    exportar_excel(nulos, dupes, outliers, fechas_mal, emails_mal, casing, negativos, scores)

    print("\nTodo listo. Resultados en outputs/\n")


if __name__ == "__main__":
    main()
