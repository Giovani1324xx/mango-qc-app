"""
Módulo de análisis avanzado:
  - Detección de datos atípicos (IQR, Z-score, Grubbs)
  - Reglas de Western Electric (Nelson) para gráficos de control
  - Estadísticas descriptivas completas
"""

import numpy as np
import pandas as pd
from scipy import stats
import plotly.graph_objects as go
from plotly.subplots import make_subplots

COLORS = {
    "primary": "#F5A623",
    "line":    "#4FC3F7",
    "danger":  "#EF5350",
    "warn":    "#FFD54F",
    "cl":      "#66BB6A",
    "bg":      "#1A1A2E",
    "plot":    "#16213E",
}


# ════════════════════════════════════════════════════════════════════════════
# ESTADÍSTICAS DESCRIPTIVAS
# ════════════════════════════════════════════════════════════════════════════

def estadisticas_descriptivas(df_valores):
    """Calcula estadísticas descriptivas completas."""
    vals = df_valores["valor"].dropna().values

    q1, q3 = np.percentile(vals, [25, 75])
    iqr    = q3 - q1

    return {
        "n":           len(vals),
        "media":       float(np.mean(vals)),
        "mediana":     float(np.median(vals)),
        "moda":        float(stats.mode(vals, keepdims=True).mode[0]),
        "desv_std":    float(np.std(vals, ddof=1)),
        "varianza":    float(np.var(vals, ddof=1)),
        "cv_pct":      float(np.std(vals, ddof=1) / np.mean(vals) * 100),
        "min":         float(np.min(vals)),
        "max":         float(np.max(vals)),
        "rango":       float(np.max(vals) - np.min(vals)),
        "q1":          float(q1),
        "q3":          float(q3),
        "iqr":         float(iqr),
        "asimetria":   float(stats.skew(vals)),
        "curtosis":    float(stats.kurtosis(vals)),   # exceso de curtosis
        "error_std":   float(np.std(vals, ddof=1) / np.sqrt(len(vals))),
        "ic_inf_95":   float(np.mean(vals) - 1.96 * np.std(vals, ddof=1) / np.sqrt(len(vals))),
        "ic_sup_95":   float(np.mean(vals) + 1.96 * np.std(vals, ddof=1) / np.sqrt(len(vals))),
        "valores":     vals,
    }


def grafico_descriptivo(ed, variable_nombre="Variable", unidad=""):
    """Boxplot + histograma lado a lado."""
    vals = ed["valores"]

    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=["Distribución (Histograma)", "Diagrama de Caja (Boxplot)"],
        column_widths=[0.65, 0.35],
    )

    # Histograma
    fig.add_trace(go.Histogram(
        x=vals, nbinsx=15, name="Frecuencia",
        marker_color=COLORS["primary"], opacity=0.8,
        hovertemplate="Valor: %{x}<br>Frecuencia: %{y}<extra></extra>",
    ), row=1, col=1)

    # Líneas de referencia
    for val, label, color in [
        (ed["media"],   f"Media={ed['media']:.3f}",   COLORS["cl"]),
        (ed["mediana"], f"Med={ed['mediana']:.3f}",   "#CE93D8"),
    ]:
        fig.add_vline(x=val, line_color=color, line_dash="dash",
                      annotation_text=label, annotation_position="top",
                      row=1, col=1)

    # Boxplot
    fig.add_trace(go.Box(
        y=vals, name=variable_nombre,
        marker_color=COLORS["primary"],
        boxmean="sd",
        hovertemplate="Valor: %{y}<extra></extra>",
        boxpoints="outliers",
        marker=dict(
            outliercolor=COLORS["danger"],
            size=8, symbol="circle-open",
        ),
    ), row=1, col=2)

    fig.update_layout(
        title=f"Estadísticas Descriptivas – {variable_nombre} ({unidad})",
        template="plotly_dark",
        paper_bgcolor=COLORS["bg"], plot_bgcolor=COLORS["plot"],
        font=dict(color="white"), height=420,
        showlegend=False,
    )
    fig.update_xaxes(title_text=f"{variable_nombre} ({unidad})", row=1, col=1)
    fig.update_yaxes(title_text="Frecuencia", row=1, col=1)
    fig.update_yaxes(title_text=f"{variable_nombre} ({unidad})", row=1, col=2)
    return fig


# ════════════════════════════════════════════════════════════════════════════
# DETECCIÓN DE DATOS ATÍPICOS
# ════════════════════════════════════════════════════════════════════════════

def detectar_outliers(df_valores):
    """
    Detecta outliers por tres métodos:
      1. IQR  (Tukey) — robusto, no asume normalidad
      2. Z-score       — asume normalidad, umbral |z| > 3
      3. Grubbs        — test formal para el valor más extremo
    """
    vals  = df_valores["valor"].dropna().values
    idx   = df_valores["valor"].dropna().index
    media = np.mean(vals)
    std   = np.std(vals, ddof=1)
    q1, q3 = np.percentile(vals, [25, 75])
    iqr   = q3 - q1

    # ── IQR ──────────────────────────────────────────────────────────────────
    lim_inf_iqr = q1 - 1.5 * iqr
    lim_sup_iqr = q3 + 1.5 * iqr
    lim_inf_ext = q1 - 3.0 * iqr   # outlier extremo
    lim_sup_ext = q3 + 3.0 * iqr

    outliers_iqr = []
    for i, v in zip(idx, vals):
        if v < lim_inf_ext or v > lim_sup_ext:
            outliers_iqr.append({"indice": i, "valor": v, "tipo": "Extremo (3xIQR)"})
        elif v < lim_inf_iqr or v > lim_sup_iqr:
            outliers_iqr.append({"indice": i, "valor": v, "tipo": "Moderado (1.5xIQR)"})

    # ── Z-score ───────────────────────────────────────────────────────────────
    z_scores = (vals - media) / std if std > 0 else np.zeros_like(vals)
    outliers_z = [
        {"indice": i, "valor": v, "z_score": round(z, 3)}
        for i, v, z in zip(idx, vals, z_scores) if abs(z) > 3
    ]

    # ── Grubbs (G-test) ───────────────────────────────────────────────────────
    n = len(vals)
    G_stat = max(abs(vals - media)) / std if std > 0 else 0
    # Valor crítico aproximado al 5%
    t_crit = stats.t.ppf(1 - 0.05 / (2 * n), df=n - 2)
    G_crit = ((n - 1) / np.sqrt(n)) * np.sqrt(t_crit**2 / (n - 2 + t_crit**2))
    grubbs_outlier = bool(G_stat > G_crit)
    valor_extremo  = vals[np.argmax(abs(vals - media))]

    return {
        "vals":          vals,
        "media":         media,
        "std":           std,
        "q1":            q1,
        "q3":            q3,
        "iqr":           iqr,
        "lim_inf_iqr":   lim_inf_iqr,
        "lim_sup_iqr":   lim_sup_iqr,
        "lim_inf_ext":   lim_inf_ext,
        "lim_sup_ext":   lim_sup_ext,
        "outliers_iqr":  outliers_iqr,
        "z_scores":      z_scores,
        "outliers_z":    outliers_z,
        "G_stat":        round(float(G_stat), 4),
        "G_crit":        round(float(G_crit), 4),
        "grubbs_outlier": grubbs_outlier,
        "valor_extremo": float(valor_extremo),
        "n":             n,
    }


def grafico_outliers(res, variable_nombre="Variable", unidad=""):
    """Gráfico de secuencia con zonas de outliers marcadas."""
    vals  = res["vals"]
    n     = len(vals)
    idx   = list(range(1, n + 1))

    fig = go.Figure()

    # Zonas IQR
    fig.add_hrect(y0=res["lim_inf_iqr"], y1=res["lim_sup_iqr"],
                  fillcolor="rgba(102,187,106,0.08)", line_width=0,
                  annotation_text="Zona normal (1.5xIQR)", annotation_position="top left")
    fig.add_hrect(y0=res["lim_inf_ext"], y1=res["lim_inf_iqr"],
                  fillcolor="rgba(255,213,79,0.12)", line_width=0)
    fig.add_hrect(y0=res["lim_sup_iqr"], y1=res["lim_sup_ext"],
                  fillcolor="rgba(255,213,79,0.12)", line_width=0,
                  annotation_text="Zona moderada (3xIQR)", annotation_position="top right")

    # Líneas de referencia
    for val, label, color, dash in [
        (res["lim_sup_ext"], f"Límite ext sup={res['lim_sup_ext']:.2f}", COLORS["danger"], "dash"),
        (res["lim_sup_iqr"], f"Límite sup={res['lim_sup_iqr']:.2f}",    COLORS["warn"],   "dot"),
        (res["media"],       f"Media={res['media']:.3f}",                COLORS["cl"],     "solid"),
        (res["lim_inf_iqr"], f"Límite inf={res['lim_inf_iqr']:.2f}",    COLORS["warn"],   "dot"),
        (res["lim_inf_ext"], f"Límite ext inf={res['lim_inf_ext']:.2f}", COLORS["danger"], "dash"),
    ]:
        fig.add_hline(y=val, line_color=color, line_dash=dash,
                      annotation_text=label, annotation_position="right")

    # Datos normales
    outlier_indices_iqr = {o["indice"] - 1 for o in res["outliers_iqr"]}
    outlier_indices_z   = set(res["outliers_z"][i]["indice"] - 1
                               for i in range(len(res["outliers_z"]))) if res["outliers_z"] else set()
    todos_outliers = outlier_indices_iqr | outlier_indices_z

    normales_x = [i+1 for i in range(n) if i not in todos_outliers]
    normales_y = [vals[i] for i in range(n) if i not in todos_outliers]
    outlier_x  = [i+1 for i in range(n) if i in todos_outliers]
    outlier_y  = [vals[i] for i in range(n) if i in todos_outliers]

    fig.add_trace(go.Scatter(
        x=idx, y=vals, mode="lines",
        line=dict(color="rgba(79,195,247,0.4)", width=1),
        showlegend=False, hoverinfo="skip",
    ))
    fig.add_trace(go.Scatter(
        x=normales_x, y=normales_y, mode="markers", name="Normal",
        marker=dict(color=COLORS["line"], size=6),
        hovertemplate="Obs %{x}: %{y}<extra></extra>",
    ))
    if outlier_x:
        fig.add_trace(go.Scatter(
            x=outlier_x, y=outlier_y, mode="markers", name="Atípico",
            marker=dict(color=COLORS["danger"], size=11, symbol="diamond"),
            hovertemplate="⚠ Obs %{x}: %{y}<extra></extra>",
        ))

    fig.update_layout(
        title=f"Detección de Datos Atípicos – {variable_nombre} ({unidad})",
        xaxis_title="Observación",
        yaxis_title=f"{variable_nombre} ({unidad})",
        template="plotly_dark",
        paper_bgcolor=COLORS["bg"], plot_bgcolor=COLORS["plot"],
        font=dict(color="white"), height=420,
        legend=dict(orientation="h", y=-0.15),
    )
    return fig


# ════════════════════════════════════════════════════════════════════════════
# REGLAS DE WESTERN ELECTRIC (Nelson)
# ════════════════════════════════════════════════════════════════════════════

def reglas_western_electric(xbar_series, cl, ucl, lcl):
    """
    Evalúa las 8 reglas de Western Electric / Nelson sobre la serie X̄.
    Retorna lista de violaciones con subgrupos afectados.
    """
    x   = np.array(xbar_series)
    n   = len(x)
    sigma = (ucl - cl) / 3   # 1 sigma estimado

    violaciones = []

    # ── Regla 1: 1 punto más allá de ±3σ (ya detectado, incluimos para completitud)
    r1 = [i+1 for i in range(n) if x[i] > cl + 3*sigma or x[i] < cl - 3*sigma]
    if r1:
        violaciones.append({
            "regla": 1,
            "descripcion": "1 punto fuera de ±3σ (fuera de límites de control)",
            "subgrupos": r1,
            "gravedad": "alta",
        })

    # ── Regla 2: 9 puntos consecutivos en el mismo lado de la línea central
    r2 = []
    for i in range(n - 8):
        segmento = x[i:i+9]
        if all(v > cl for v in segmento) or all(v < cl for v in segmento):
            r2 += list(range(i+1, i+10))
    r2 = sorted(set(r2))
    if r2:
        violaciones.append({
            "regla": 2,
            "descripcion": "9 puntos consecutivos al mismo lado de la línea central (tendencia/sesgo)",
            "subgrupos": r2,
            "gravedad": "alta",
        })

    # ── Regla 3: 6 puntos consecutivos en tendencia monótona (subida o bajada)
    r3 = []
    for i in range(n - 5):
        seg = x[i:i+6]
        if all(seg[j] < seg[j+1] for j in range(5)) or all(seg[j] > seg[j+1] for j in range(5)):
            r3 += list(range(i+1, i+7))
    r3 = sorted(set(r3))
    if r3:
        violaciones.append({
            "regla": 3,
            "descripcion": "6 puntos consecutivos con tendencia continua (subida o bajada)",
            "subgrupos": r3,
            "gravedad": "media",
        })

    # ── Regla 4: 14 puntos alternando arriba-abajo
    r4 = []
    for i in range(n - 13):
        seg = x[i:i+14]
        alterna = all(
            (seg[j] > seg[j-1]) != (seg[j+1] > seg[j])
            for j in range(1, 13)
        )
        if alterna:
            r4 += list(range(i+1, i+15))
    r4 = sorted(set(r4))
    if r4:
        violaciones.append({
            "regla": 4,
            "descripcion": "14 puntos alternando consistentemente arriba-abajo (patrón zigzag)",
            "subgrupos": r4,
            "gravedad": "media",
        })

    # ── Regla 5: 2 de 3 puntos consecutivos más allá de ±2σ (mismo lado)
    r5 = []
    for i in range(n - 2):
        seg = x[i:i+3]
        if sum(1 for v in seg if v > cl + 2*sigma) >= 2:
            r5 += [i+1, i+2, i+3]
        if sum(1 for v in seg if v < cl - 2*sigma) >= 2:
            r5 += [i+1, i+2, i+3]
    r5 = sorted(set(r5))
    if r5:
        violaciones.append({
            "regla": 5,
            "descripcion": "2 de 3 puntos consecutivos más allá de ±2σ (mismo lado)",
            "subgrupos": r5,
            "gravedad": "media",
        })

    # ── Regla 6: 4 de 5 puntos consecutivos más allá de ±1σ (mismo lado)
    r6 = []
    for i in range(n - 4):
        seg = x[i:i+5]
        if sum(1 for v in seg if v > cl + sigma) >= 4:
            r6 += list(range(i+1, i+6))
        if sum(1 for v in seg if v < cl - sigma) >= 4:
            r6 += list(range(i+1, i+6))
    r6 = sorted(set(r6))
    if r6:
        violaciones.append({
            "regla": 6,
            "descripcion": "4 de 5 puntos consecutivos más allá de ±1σ (mismo lado)",
            "subgrupos": r6,
            "gravedad": "baja",
        })

    # ── Regla 7: 15 puntos consecutivos dentro de ±1σ (hugging the center line)
    r7 = []
    for i in range(n - 14):
        seg = x[i:i+15]
        if all(cl - sigma < v < cl + sigma for v in seg):
            r7 += list(range(i+1, i+16))
    r7 = sorted(set(r7))
    if r7:
        violaciones.append({
            "regla": 7,
            "descripcion": "15 puntos consecutivos dentro de ±1σ (estratificación)",
            "subgrupos": r7,
            "gravedad": "baja",
        })

    # ── Regla 8: 8 puntos consecutivos fuera de ±1σ (ambos lados, ninguno en zona central)
    r8 = []
    for i in range(n - 7):
        seg = x[i:i+8]
        if all(abs(v - cl) > sigma for v in seg):
            r8 += list(range(i+1, i+9))
    r8 = sorted(set(r8))
    if r8:
        violaciones.append({
            "regla": 8,
            "descripcion": "8 puntos consecutivos fuera de ±1σ (mezcla de dos procesos)",
            "subgrupos": r8,
            "gravedad": "media",
        })

    return violaciones


def grafico_western_electric(xbar_series, cl, ucl, lcl, violaciones,
                              titulo="Reglas Western Electric", unidad=""):
    """Gráfico X̄ con zonas sigma y violaciones coloreadas."""
    x   = np.array(xbar_series)
    sub = list(range(1, len(x) + 1))
    sigma = (ucl - cl) / 3

    fig = go.Figure()

    # Zonas sigma coloreadas
    zona_cfg = [
        (cl + 2*sigma, cl + 3*sigma, "rgba(239,83,80,0.12)"),
        (cl - 3*sigma, cl - 2*sigma, "rgba(239,83,80,0.12)"),
        (cl + sigma,   cl + 2*sigma, "rgba(255,213,79,0.10)"),
        (cl - 2*sigma, cl - sigma,   "rgba(255,213,79,0.10)"),
        (cl - sigma,   cl + sigma,   "rgba(102,187,106,0.08)"),
    ]
    for y0, y1, color in zona_cfg:
        fig.add_hrect(y0=y0, y1=y1, fillcolor=color, line_width=0)

    # Líneas sigma
    for val, label, color, dash in [
        (ucl,          f"UCL (+3σ)={ucl:.3f}",   "#EF5350", "dash"),
        (cl + 2*sigma, f"+2σ={cl+2*sigma:.3f}",  "#FFD54F", "dot"),
        (cl + sigma,   f"+1σ={cl+sigma:.3f}",    "#A5D6A7", "dot"),
        (cl,           f"CL={cl:.3f}",            "#66BB6A", "solid"),
        (cl - sigma,   f"-1σ={cl-sigma:.3f}",    "#A5D6A7", "dot"),
        (cl - 2*sigma, f"-2σ={cl-2*sigma:.3f}",  "#FFD54F", "dot"),
        (lcl,          f"LCL (-3σ)={lcl:.3f}",   "#EF5350", "dash"),
    ]:
        fig.add_hline(y=val, line_color=color, line_dash=dash,
                      annotation_text=label, annotation_position="right",
                      annotation_font_size=10)

    # Identificar subgrupos violados
    violados = set()
    for v in violaciones:
        violados.update(v["subgrupos"])

    norm_x = [s for s in sub if s not in violados]
    norm_y = [x[s-1] for s in norm_x]
    viol_x = [s for s in sub if s in violados]
    viol_y = [x[s-1] for s in viol_x]

    fig.add_trace(go.Scatter(x=sub, y=x, mode="lines",
                             line=dict(color="rgba(79,195,247,0.5)", width=1.5),
                             showlegend=False, hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=norm_x, y=norm_y, mode="markers",
                             name="En control", marker=dict(color="#4FC3F7", size=7),
                             hovertemplate="Subgrupo %{x}: %{y:.3f}<extra></extra>"))
    if viol_x:
        fig.add_trace(go.Scatter(x=viol_x, y=viol_y, mode="markers",
                                 name="Viola regla WE",
                                 marker=dict(color="#FF7043", size=11, symbol="star"),
                                 hovertemplate="⚡ Subgrupo %{x}: %{y:.3f}<extra></extra>"))

    fig.update_layout(
        title=titulo, xaxis_title="Subgrupo",
        yaxis_title=f"X̄ ({unidad})",
        template="plotly_dark",
        paper_bgcolor=COLORS["bg"], plot_bgcolor=COLORS["plot"],
        font=dict(color="white"), height=460,
        legend=dict(orientation="h", y=-0.15),
    )
    return fig
