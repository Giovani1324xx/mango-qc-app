import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

COLORS = {
    "primary": "#F5A623",
    "secondary": "#2E7D32",
    "danger":  "#C62828",
    "line":    "#4FC3F7",
    "lcl":     "#EF5350",
    "ucl":     "#EF5350",
    "cl":      "#66BB6A",
    "bar":     "#F5A623",
    "cum":     "#4FC3F7",
}


def _linea(fig, y, label, color, row=1, col=1):
    fig.add_hline(y=y, line_dash="dash", line_color=color,
                  annotation_text=f"{label}={y:.4f}",
                  annotation_position="top right", row=row, col=col)


def _puntos_fuera(fig, sub, serie, ucl, lcl, row=1):
    mask = (serie > ucl) | (serie < lcl)
    fuera_idx = [s for s, m in zip(sub, mask) if m]
    fuera_y   = [v for v, m in zip(serie, mask) if m]
    if fuera_idx:
        fig.add_trace(go.Scatter(x=fuera_idx, y=fuera_y,
                                 mode="markers", name="Fuera de control",
                                 marker=dict(color=COLORS["danger"], size=12, symbol="x")),
                      row=row, col=1)
    return fuera_idx


def _layout(fig, titulo):
    fig.update_layout(
        title=titulo, template="plotly_dark",
        paper_bgcolor="#1A1A2E", plot_bgcolor="#16213E",
        font=dict(color="white"), height=420,
        legend=dict(orientation="h", y=-0.15),
    )


# ─── GRÁFICO P ──────────────────────────────────────────────────────────────

def calcular_grafico_p(df_atrib):
    sub  = df_atrib["subgrupo"].values
    n    = df_atrib["n_inspeccionados"].values.astype(float)
    d    = df_atrib["defectuosos"].values.astype(float)
    p    = d / n
    p_bar = d.sum() / n.sum()

    ucl = p_bar + 3 * np.sqrt(p_bar * (1 - p_bar) / n)
    lcl = np.maximum(0, p_bar - 3 * np.sqrt(p_bar * (1 - p_bar) / n))

    return {"sub": sub, "p": p, "p_bar": p_bar, "UCL": ucl, "LCL": lcl, "n": n}


def grafico_p(res, titulo="Gráfico P – Proporción de Defectuosos"):
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=res["sub"], y=res["p"], mode="lines+markers",
                             name="p", line=dict(color=COLORS["line"], width=2),
                             marker=dict(size=7)))
    fig.add_trace(go.Scatter(x=res["sub"], y=res["UCL"], mode="lines",
                             name="UCL", line=dict(color=COLORS["ucl"], dash="dash", width=1.5)))
    fig.add_trace(go.Scatter(x=res["sub"], y=res["LCL"], mode="lines",
                             name="LCL", line=dict(color=COLORS["lcl"], dash="dash", width=1.5)))
    fig.add_hline(y=res["p_bar"], line_color=COLORS["cl"], line_dash="dot",
                  annotation_text=f"p̄={res['p_bar']:.4f}", annotation_position="top right")

    _puntos_fuera(fig, res["sub"], res["p"], res["UCL"], res["LCL"])
    _layout(fig, titulo)
    fig.update_xaxes(title_text="Subgrupo")
    fig.update_yaxes(title_text="Proporción defectuosa (p)")
    return fig


# ─── GRÁFICO NP ─────────────────────────────────────────────────────────────

def calcular_grafico_np(df_atrib):
    sub  = df_atrib["subgrupo"].values
    n    = df_atrib["n_inspeccionados"].values.astype(float)
    d    = df_atrib["defectuosos"].values.astype(float)
    n0   = n[0]  # tamaño fijo
    p_bar = d.sum() / n.sum()
    np_bar = n0 * p_bar

    ucl = np_bar + 3 * np.sqrt(np_bar * (1 - p_bar))
    lcl = max(0, np_bar - 3 * np.sqrt(np_bar * (1 - p_bar)))

    return {"sub": sub, "np": d, "np_bar": np_bar, "UCL": ucl, "LCL": lcl}


def grafico_np(res, titulo="Gráfico NP – Número de Defectuosos"):
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=res["sub"], y=res["np"], mode="lines+markers",
                             name="np", line=dict(color=COLORS["line"], width=2),
                             marker=dict(size=7)))
    fig.add_hline(y=res["UCL"], line_color=COLORS["ucl"], line_dash="dash",
                  annotation_text=f"UCL={res['UCL']:.3f}", annotation_position="top right")
    fig.add_hline(y=res["LCL"], line_color=COLORS["lcl"], line_dash="dash",
                  annotation_text=f"LCL={res['LCL']:.3f}", annotation_position="top right")
    fig.add_hline(y=res["np_bar"], line_color=COLORS["cl"], line_dash="dot",
                  annotation_text=f"n̄p={res['np_bar']:.3f}", annotation_position="top right")

    _puntos_fuera(fig, res["sub"], res["np"],
                  np.full(len(res["sub"]), res["UCL"]),
                  np.full(len(res["sub"]), res["LCL"]))
    _layout(fig, titulo)
    fig.update_xaxes(title_text="Subgrupo")
    fig.update_yaxes(title_text="Número defectuosos (np)")
    return fig


# ─── GRÁFICO C ──────────────────────────────────────────────────────────────

def calcular_grafico_c(df_atrib):
    sub   = df_atrib["subgrupo"].values
    c_arr = df_atrib["defectuosos"].values.astype(float)
    c_bar = c_arr.mean()

    ucl = c_bar + 3 * np.sqrt(c_bar)
    lcl = max(0, c_bar - 3 * np.sqrt(c_bar))

    return {"sub": sub, "c": c_arr, "c_bar": c_bar, "UCL": ucl, "LCL": lcl}


def grafico_c(res, titulo="Gráfico C – Número de Defectos"):
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=res["sub"], y=res["c"], mode="lines+markers",
                             name="c", line=dict(color=COLORS["line"], width=2),
                             marker=dict(size=7)))
    fig.add_hline(y=res["UCL"], line_color=COLORS["ucl"], line_dash="dash",
                  annotation_text=f"UCL={res['UCL']:.3f}", annotation_position="top right")
    fig.add_hline(y=res["LCL"], line_color=COLORS["lcl"], line_dash="dash",
                  annotation_text=f"LCL={res['LCL']:.3f}", annotation_position="top right")
    fig.add_hline(y=res["c_bar"], line_color=COLORS["cl"], line_dash="dot",
                  annotation_text=f"c̄={res['c_bar']:.3f}", annotation_position="top right")

    _puntos_fuera(fig, res["sub"], res["c"],
                  np.full(len(res["sub"]), res["UCL"]),
                  np.full(len(res["sub"]), res["LCL"]))
    _layout(fig, titulo)
    fig.update_xaxes(title_text="Subgrupo")
    fig.update_yaxes(title_text="Número de defectos (c)")
    return fig


# ─── GRÁFICO U ──────────────────────────────────────────────────────────────

def calcular_grafico_u(df_atrib):
    sub  = df_atrib["subgrupo"].values
    n    = df_atrib["n_inspeccionados"].values.astype(float)
    c    = df_atrib["defectuosos"].values.astype(float)
    u    = c / n
    u_bar = c.sum() / n.sum()

    ucl = u_bar + 3 * np.sqrt(u_bar / n)
    lcl = np.maximum(0, u_bar - 3 * np.sqrt(u_bar / n))

    return {"sub": sub, "u": u, "u_bar": u_bar, "UCL": ucl, "LCL": lcl}


def grafico_u(res, titulo="Gráfico U – Defectos por Unidad"):
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=res["sub"], y=res["u"], mode="lines+markers",
                             name="u", line=dict(color=COLORS["line"], width=2),
                             marker=dict(size=7)))
    fig.add_trace(go.Scatter(x=res["sub"], y=res["UCL"], mode="lines",
                             name="UCL", line=dict(color=COLORS["ucl"], dash="dash", width=1.5)))
    fig.add_trace(go.Scatter(x=res["sub"], y=res["LCL"], mode="lines",
                             name="LCL", line=dict(color=COLORS["lcl"], dash="dash", width=1.5)))
    fig.add_hline(y=res["u_bar"], line_color=COLORS["cl"], line_dash="dot",
                  annotation_text=f"ū={res['u_bar']:.4f}", annotation_position="top right")

    _puntos_fuera(fig, res["sub"], res["u"], res["UCL"], res["LCL"])
    _layout(fig, titulo)
    fig.update_xaxes(title_text="Subgrupo")
    fig.update_yaxes(title_text="Defectos por unidad (u)")
    return fig


# ─── DIAGRAMA DE PARETO ──────────────────────────────────────────────────────

def grafico_pareto(categorias, frecuencias, titulo="Diagrama de Pareto"):
    df = pd.DataFrame({"categoria": categorias, "frecuencia": frecuencias})
    df = df.sort_values("frecuencia", ascending=False).reset_index(drop=True)
    df["acumulado"] = df["frecuencia"].cumsum()
    df["pct_acum"]  = df["acumulado"] / df["frecuencia"].sum() * 100

    fig = make_subplots(specs=[[{"secondary_y": True}]])

    fig.add_trace(go.Bar(x=df["categoria"], y=df["frecuencia"],
                         name="Frecuencia", marker_color=COLORS["bar"],
                         opacity=0.85), secondary_y=False)

    fig.add_trace(go.Scatter(x=df["categoria"], y=df["pct_acum"],
                             mode="lines+markers+text",
                             name="% Acumulado",
                             text=[f"{v:.1f}%" for v in df["pct_acum"]],
                             textposition="top center",
                             line=dict(color=COLORS["cum"], width=2.5),
                             marker=dict(size=8)), secondary_y=True)

    fig.add_hline(y=80, line_color="#FFD54F", line_dash="dash",
                  annotation_text="80%", annotation_position="top right",
                  secondary_y=True)

    fig.update_layout(title=titulo, template="plotly_dark",
                      paper_bgcolor="#1A1A2E", plot_bgcolor="#16213E",
                      font=dict(color="white"), height=440,
                      legend=dict(orientation="h", y=-0.15))
    fig.update_yaxes(title_text="Frecuencia", secondary_y=False)
    fig.update_yaxes(title_text="% Acumulado", secondary_y=True, range=[0, 110])
    return fig
