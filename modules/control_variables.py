import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy import stats

# ─── Constantes d2, d3, A2, D3, D4, A3, B3, B4 ────────────────────────────
CONTROL_CONSTANTS = {
    2:  {"d2": 1.128, "d3": 0.853, "A2": 1.880, "D3": 0,     "D4": 3.267, "A3": 2.659, "B3": 0,     "B4": 3.267},
    3:  {"d2": 1.693, "d3": 0.888, "A2": 1.023, "D3": 0,     "D4": 2.574, "A3": 1.954, "B3": 0,     "B4": 2.568},
    4:  {"d2": 2.059, "d3": 0.880, "A2": 0.729, "D3": 0,     "D4": 2.282, "A3": 1.628, "B3": 0,     "B4": 2.266},
    5:  {"d2": 2.326, "d3": 0.864, "A2": 0.577, "D3": 0,     "D4": 2.115, "A3": 1.427, "B3": 0,     "B4": 2.089},
    6:  {"d2": 2.534, "d3": 0.848, "A2": 0.483, "D3": 0,     "D4": 2.004, "A3": 1.287, "B3": 0.030, "B4": 1.970},
    7:  {"d2": 2.704, "d3": 0.833, "A2": 0.419, "D3": 0.076, "D4": 1.924, "A3": 1.182, "B3": 0.118, "B4": 1.882},
    8:  {"d2": 2.847, "d3": 0.820, "A2": 0.373, "D3": 0.136, "D4": 1.864, "A3": 1.099, "B3": 0.185, "B4": 1.815},
    9:  {"d2": 2.970, "d3": 0.808, "A2": 0.337, "D3": 0.184, "D4": 1.816, "A3": 1.032, "B3": 0.239, "B4": 1.761},
    10: {"d2": 3.078, "d3": 0.797, "A2": 0.308, "D3": 0.223, "D4": 1.777, "A3": 0.975, "B3": 0.284, "B4": 1.716},
}

COLORS = {
    "primary": "#F5A623",
    "secondary": "#2E7D32",
    "danger": "#C62828",
    "warn": "#F57F17",
    "bg": "#1A1A2E",
    "line": "#4FC3F7",
    "lcl": "#EF5350",
    "ucl": "#EF5350",
    "cl":  "#66BB6A",
}


def _get_const(n, key):
    n = min(max(n, 2), 10)
    return CONTROL_CONSTANTS[n][key]


def preparar_subgrupos(df_valores, tamanio_subgrupo):
    """Convierte datos en matriz de subgrupos."""
    df_pivot = df_valores.pivot_table(
        index="subgrupo", columns="muestra", values="valor", aggfunc="first"
    )
    return df_pivot


def calcular_xbar_r(df_valores, tamanio_subgrupo):
    pivot = preparar_subgrupos(df_valores, tamanio_subgrupo)
    n = tamanio_subgrupo
    xbar = pivot.mean(axis=1)
    R = pivot.max(axis=1) - pivot.min(axis=1)

    xbar_bar = xbar.mean()
    R_bar = R.mean()

    A2 = _get_const(n, "A2")
    D3 = _get_const(n, "D3")
    D4 = _get_const(n, "D4")

    ucl_x = xbar_bar + A2 * R_bar
    lcl_x = xbar_bar - A2 * R_bar
    ucl_r = D4 * R_bar
    lcl_r = D3 * R_bar

    fuera_x = xbar[(xbar > ucl_x) | (xbar < lcl_x)].index.tolist()
    fuera_r = R[(R > ucl_r) | (R < lcl_r)].index.tolist()

    return {
        "xbar": xbar, "R": R,
        "xbar_bar": xbar_bar, "R_bar": R_bar,
        "UCL_X": ucl_x, "LCL_X": lcl_x,
        "UCL_R": ucl_r, "LCL_R": lcl_r,
        "fuera_control_X": fuera_x,
        "fuera_control_R": fuera_r,
    }


def calcular_xbar_s(df_valores, tamanio_subgrupo):
    pivot = preparar_subgrupos(df_valores, tamanio_subgrupo)
    n = tamanio_subgrupo
    xbar = pivot.mean(axis=1)
    S = pivot.std(axis=1, ddof=1)

    xbar_bar = xbar.mean()
    S_bar = S.mean()

    A3 = _get_const(n, "A3")
    B3 = _get_const(n, "B3")
    B4 = _get_const(n, "B4")

    ucl_x = xbar_bar + A3 * S_bar
    lcl_x = xbar_bar - A3 * S_bar
    ucl_s = B4 * S_bar
    lcl_s = B3 * S_bar

    fuera_x = xbar[(xbar > ucl_x) | (xbar < lcl_x)].index.tolist()
    fuera_s = S[(S > ucl_s) | (S < lcl_s)].index.tolist()

    return {
        "xbar": xbar, "S": S,
        "xbar_bar": xbar_bar, "S_bar": S_bar,
        "UCL_X": ucl_x, "LCL_X": lcl_x,
        "UCL_S": ucl_s, "LCL_S": lcl_s,
        "fuera_control_X": fuera_x,
        "fuera_control_S": fuera_s,
    }


def grafico_xbar_r(resultados, titulo="Gráfico X̄ – R", unidad=""):
    fig = make_subplots(rows=2, cols=1,
                        subplot_titles=["Gráfico X̄ (Medias)", "Gráfico R (Rangos)"],
                        shared_xaxes=True, vertical_spacing=0.12)

    sub = list(resultados["xbar"].index)

    # ─── X̄ ─────────────────────────────────────────────────────────────────
    fig.add_trace(go.Scatter(x=sub, y=resultados["xbar"].values,
                             mode="lines+markers", name="X̄",
                             line=dict(color=COLORS["line"], width=2),
                             marker=dict(size=7)), row=1, col=1)
    for label, val, color in [
        ("UCL", resultados["UCL_X"], COLORS["ucl"]),
        ("CL",  resultados["xbar_bar"], COLORS["cl"]),
        ("LCL", resultados["LCL_X"], COLORS["lcl"]),
    ]:
        fig.add_hline(y=val, line_dash="dash", line_color=color,
                      annotation_text=f"{label}={val:.4f} {unidad}",
                      annotation_position="top right", row=1, col=1)

    # Puntos fuera de control
    fc_x = resultados["fuera_control_X"]
    if fc_x:
        y_fc = resultados["xbar"][fc_x]
        fig.add_trace(go.Scatter(x=fc_x, y=y_fc.values,
                                 mode="markers", name="Fuera X̄",
                                 marker=dict(color=COLORS["danger"], size=12, symbol="x")),
                      row=1, col=1)

    # ─── R ──────────────────────────────────────────────────────────────────
    fig.add_trace(go.Scatter(x=sub, y=resultados["R"].values,
                             mode="lines+markers", name="R",
                             line=dict(color="#CE93D8", width=2),
                             marker=dict(size=7)), row=2, col=1)
    for label, val, color in [
        ("UCL", resultados["UCL_R"], COLORS["ucl"]),
        ("CL",  resultados["R_bar"], COLORS["cl"]),
        ("LCL", resultados["LCL_R"], COLORS["lcl"]),
    ]:
        fig.add_hline(y=val, line_dash="dash", line_color=color,
                      annotation_text=f"{label}={val:.4f}",
                      annotation_position="top right", row=2, col=1)

    fc_r = resultados["fuera_control_R"]
    if fc_r:
        y_fc = resultados["R"][fc_r]
        fig.add_trace(go.Scatter(x=fc_r, y=y_fc.values,
                                 mode="markers", name="Fuera R",
                                 marker=dict(color=COLORS["danger"], size=12, symbol="x")),
                      row=2, col=1)

    fig.update_layout(title=titulo, template="plotly_dark",
                      paper_bgcolor="#1A1A2E", plot_bgcolor="#16213E",
                      font=dict(color="white"), height=550,
                      legend=dict(orientation="h", y=-0.15))
    fig.update_xaxes(title_text="Subgrupo", row=2, col=1)
    return fig


def grafico_xbar_s(resultados, titulo="Gráfico X̄ – S", unidad=""):
    fig = make_subplots(rows=2, cols=1,
                        subplot_titles=["Gráfico X̄ (Medias)", "Gráfico S (Desv. Estándar)"],
                        shared_xaxes=True, vertical_spacing=0.12)

    sub = list(resultados["xbar"].index)

    fig.add_trace(go.Scatter(x=sub, y=resultados["xbar"].values,
                             mode="lines+markers", name="X̄",
                             line=dict(color=COLORS["line"], width=2),
                             marker=dict(size=7)), row=1, col=1)
    for label, val, color in [
        ("UCL", resultados["UCL_X"], COLORS["ucl"]),
        ("CL",  resultados["xbar_bar"], COLORS["cl"]),
        ("LCL", resultados["LCL_X"], COLORS["lcl"]),
    ]:
        fig.add_hline(y=val, line_dash="dash", line_color=color,
                      annotation_text=f"{label}={val:.4f} {unidad}",
                      annotation_position="top right", row=1, col=1)

    fc_x = resultados["fuera_control_X"]
    if fc_x:
        y_fc = resultados["xbar"][fc_x]
        fig.add_trace(go.Scatter(x=fc_x, y=y_fc.values,
                                 mode="markers", name="Fuera X̄",
                                 marker=dict(color=COLORS["danger"], size=12, symbol="x")),
                      row=1, col=1)

    fig.add_trace(go.Scatter(x=sub, y=resultados["S"].values,
                             mode="lines+markers", name="S",
                             line=dict(color="#CE93D8", width=2),
                             marker=dict(size=7)), row=2, col=1)
    for label, val, color in [
        ("UCL", resultados["UCL_S"], COLORS["ucl"]),
        ("CL",  resultados["S_bar"], COLORS["cl"]),
        ("LCL", resultados["LCL_S"], COLORS["lcl"]),
    ]:
        fig.add_hline(y=val, line_dash="dash", line_color=color,
                      annotation_text=f"{label}={val:.4f}",
                      annotation_position="top right", row=2, col=1)

    fc_s = resultados["fuera_control_S"]
    if fc_s:
        y_fc = resultados["S"][fc_s]
        fig.add_trace(go.Scatter(x=fc_s, y=y_fc.values,
                                 mode="markers", name="Fuera S",
                                 marker=dict(color=COLORS["danger"], size=12, symbol="x")),
                      row=2, col=1)

    fig.update_layout(title=titulo, template="plotly_dark",
                      paper_bgcolor="#1A1A2E", plot_bgcolor="#16213E",
                      font=dict(color="white"), height=550,
                      legend=dict(orientation="h", y=-0.15))
    fig.update_xaxes(title_text="Subgrupo", row=2, col=1)
    return fig


# ─── NORMALIDAD ─────────────────────────────────────────────────────────────

def prueba_normalidad(df_valores):
    valores = df_valores["valor"].dropna().values

    sw_stat, sw_p = stats.shapiro(valores)
    ad_result = stats.anderson(valores, dist="norm")
    ad_stat = float(ad_result.statistic)
    ad_critico = float(ad_result.critical_values[2])  # nivel 5%

    return {
        "n": len(valores),
        "media": np.mean(valores),
        "desv_std": np.std(valores, ddof=1),
        "shapiro_stat": sw_stat,
        "shapiro_p": sw_p,
        "shapiro_normal": sw_p > 0.05,
        "anderson_stat": ad_stat,
        "anderson_critico_5": ad_critico,
        "anderson_normal": ad_stat < ad_critico,
        "valores": valores,
    }


def grafico_normalidad(resultados_normalidad, variable_nombre="Variable"):
    valores = resultados_normalidad["valores"]
    media = resultados_normalidad["media"]
    std = resultados_normalidad["desv_std"]

    fig = make_subplots(rows=1, cols=2,
                        subplot_titles=["Histograma + Curva Normal", "Gráfico Q-Q"])

    # ─── Histograma ─────────────────────────────────────────────────────────
    fig.add_trace(go.Histogram(x=valores, nbinsx=15,
                               name="Datos", marker_color=COLORS["primary"],
                               opacity=0.75, histnorm="probability density"), row=1, col=1)

    x_norm = np.linspace(valores.min(), valores.max(), 200)
    y_norm = stats.norm.pdf(x_norm, media, std)
    fig.add_trace(go.Scatter(x=x_norm, y=y_norm, mode="lines",
                             name="Normal teórica",
                             line=dict(color=COLORS["cl"], width=2.5)), row=1, col=1)

    # ─── Q-Q ────────────────────────────────────────────────────────────────
    qq = stats.probplot(valores, dist="norm")
    teoricos = qq[0][0]
    empiricos = qq[0][1]

    fig.add_trace(go.Scatter(x=teoricos, y=empiricos,
                             mode="markers", name="Q-Q",
                             marker=dict(color=COLORS["line"], size=6)), row=1, col=2)

    slope, intercept = qq[1][0], qq[1][1]
    x_line = np.array([teoricos.min(), teoricos.max()])
    fig.add_trace(go.Scatter(x=x_line, y=slope * x_line + intercept,
                             mode="lines", name="Línea normal",
                             line=dict(color=COLORS["cl"], width=2, dash="dash")), row=1, col=2)

    fig.update_layout(title=f"Análisis de Normalidad – {variable_nombre}",
                      template="plotly_dark",
                      paper_bgcolor="#1A1A2E", plot_bgcolor="#16213E",
                      font=dict(color="white"), height=420,
                      legend=dict(orientation="h", y=-0.15))
    return fig


# ─── CAPACIDAD DEL PROCESO ───────────────────────────────────────────────────

def calcular_capacidad(df_valores, lsl, usl, tamanio_subgrupo):
    valores = df_valores["valor"].dropna().values
    n = tamanio_subgrupo
    media = np.mean(valores)
    std_total = np.std(valores, ddof=1)

    # Sigma dentro (usando R̄/d2)
    pivot = df_valores.pivot_table(index="subgrupo", columns="muestra",
                                   values="valor", aggfunc="first")
    R_bar = (pivot.max(axis=1) - pivot.min(axis=1)).mean()
    d2 = _get_const(n, "d2")
    sigma_dentro = R_bar / d2

    cp   = (usl - lsl) / (6 * sigma_dentro) if sigma_dentro > 0 else None
    cpu  = (usl - media) / (3 * sigma_dentro) if sigma_dentro > 0 else None
    cpl  = (media - lsl) / (3 * sigma_dentro) if sigma_dentro > 0 else None
    cpk  = min(cpu, cpl) if cpu is not None else None
    pp   = (usl - lsl) / (6 * std_total) if std_total > 0 else None
    ppu  = (usl - media) / (3 * std_total) if std_total > 0 else None
    ppl  = (media - lsl) / (3 * std_total) if std_total > 0 else None
    ppk  = min(ppu, ppl) if ppu is not None else None

    return {
        "media": media, "std_total": std_total, "sigma_dentro": sigma_dentro,
        "Cp": cp, "Cpk": cpk, "Cpu": cpu, "Cpl": cpl,
        "Pp": pp, "Ppk": ppk, "Ppu": ppu, "Ppl": ppl,
        "LSL": lsl, "USL": usl,
        "valores": valores,
    }


def grafico_capacidad(res, variable_nombre="Variable", unidad=""):
    valores = res["valores"]
    media = res["media"]
    std = res["std_total"]
    lsl = res["LSL"]
    usl = res["USL"]

    x = np.linspace(min(valores.min(), lsl - std), max(valores.max(), usl + std), 300)
    y = stats.norm.pdf(x, media, std)

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=x, y=y, fill="tozeroy", mode="lines",
                             name="Distribución", line=dict(color=COLORS["line"], width=2),
                             fillcolor="rgba(79,195,247,0.2)"))
    fig.add_vline(x=lsl, line_color=COLORS["lcl"], line_dash="dash",
                  annotation_text=f"LSL={lsl}", annotation_position="top left")
    fig.add_vline(x=usl, line_color=COLORS["ucl"], line_dash="dash",
                  annotation_text=f"USL={usl}", annotation_position="top right")
    fig.add_vline(x=media, line_color=COLORS["cl"], line_dash="dot",
                  annotation_text=f"μ={media:.3f}", annotation_position="top right")

    cpk = res["Cpk"]
    cp  = res["Cp"]
    fig.update_layout(
        title=f"Capacidad del Proceso – {variable_nombre}<br>"
              f"<sup>Cp={cp:.3f}  Cpk={cpk:.3f}  Pp={res['Pp']:.3f}  Ppk={res['Ppk']:.3f}</sup>",
        xaxis_title=f"{variable_nombre} ({unidad})",
        yaxis_title="Densidad",
        template="plotly_dark",
        paper_bgcolor="#1A1A2E", plot_bgcolor="#16213E",
        font=dict(color="white"), height=400,
    )
    return fig
