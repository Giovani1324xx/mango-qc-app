import streamlit as st
import pandas as pd
import numpy as np
import io
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from database.db import (
    init_db, insertar_lote, insertar_datos_variables, insertar_datos_atributos,
    get_lotes, get_datos_variables, get_datos_atributos, get_lote_info, eliminar_lote,
)
from modules.control_variables import (
    calcular_xbar_r, calcular_xbar_s, grafico_xbar_r, grafico_xbar_s,
    prueba_normalidad, grafico_normalidad, calcular_capacidad, grafico_capacidad,
)
from modules.control_atributos import (
    calcular_grafico_p, grafico_p,
    calcular_grafico_np, grafico_np,
    calcular_grafico_c, grafico_c,
    calcular_grafico_u, grafico_u,
    grafico_pareto,
)
from modules.exportar import exportar_excel
from modules.analisis_avanzado import (
    estadisticas_descriptivas, grafico_descriptivo,
    detectar_outliers, grafico_outliers,
    reglas_western_electric, grafico_western_electric,
)

# ── Inicialización ───────────────────────────────────────────────────────────
init_db()

st.set_page_config(
    page_title="MangoQC – Control Estadístico",
    page_icon="🥭",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS personalizado ────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

html, body, [class*="css"] {
    font-family: 'Space Grotesk', sans-serif;
    background-color: #0D1117;
    color: #E6EDF3;
}
.block-container { padding-top: 1.5rem; }

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #161B22 0%, #0D1117 100%);
    border-right: 1px solid #30363D;
}

/* Metric cards */
div[data-testid="metric-container"] {
    background: #161B22;
    border: 1px solid #30363D;
    border-radius: 10px;
    padding: 16px;
}
div[data-testid="metric-container"] label {
    color: #8B949E !important;
    font-size: 0.78rem !important;
    letter-spacing: 0.05em;
}
div[data-testid="metric-container"] div[data-testid="stMetricValue"] {
    color: #F5A623 !important;
    font-size: 1.6rem !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-weight: 600;
}

/* Botones */
.stButton > button {
    background: linear-gradient(135deg, #F5A623, #E8901A);
    color: #0D1117;
    font-weight: 700;
    border: none;
    border-radius: 8px;
    padding: 0.5rem 1.5rem;
    transition: all 0.2s ease;
}
.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 15px rgba(245, 166, 35, 0.4);
}

/* Tabs */
button[data-baseweb="tab"] {
    font-weight: 600;
    color: #8B949E !important;
}
button[data-baseweb="tab"][aria-selected="true"] {
    color: #F5A623 !important;
    border-bottom: 2px solid #F5A623 !important;
}

/* Expander */
details {
    background: #161B22 !important;
    border: 1px solid #30363D !important;
    border-radius: 8px !important;
}

/* Título principal */
.mango-title {
    font-size: 2.2rem;
    font-weight: 700;
    background: linear-gradient(135deg, #F5A623 0%, #FFD54F 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    letter-spacing: -0.02em;
    margin-bottom: 0;
}
.mango-subtitle {
    color: #8B949E;
    font-size: 0.95rem;
    margin-top: 0.1rem;
    margin-bottom: 1.5rem;
}

/* Status badges */
.badge-ok   { background:#1B4332; color:#52B788; padding:3px 10px; border-radius:20px; font-size:0.8rem; font-weight:600; }
.badge-warn { background:#3D2B1F; color:#F5A623; padding:3px 10px; border-radius:20px; font-size:0.8rem; font-weight:600; }
.badge-bad  { background:#4B1219; color:#FF6B6B; padding:3px 10px; border-radius:20px; font-size:0.8rem; font-weight:600; }

hr { border-color: #30363D; }
</style>
""", unsafe_allow_html=True)


# ────────────────────────────────────────────────────────────────────────────
# SIDEBAR
# ────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🥭 MangoQC")
    st.markdown("**Control Estadístico de Calidad**")
    st.markdown("*Universidad del Magdalena · 2026*")
    st.divider()
    menu = st.radio("Módulo", [
        "🏠 Dashboard",
        "📋 Registro de Datos",
        "📈 Gráficos de Variables",
        "📊 Gráficos de Atributos",
        "🔔 Normalidad",
        "📐 Estadísticas Descriptivas",
        "🔍 Datos Atípicos",
        "⚡ Reglas Western Electric",
        "⚙️ Capacidad del Proceso",
        "📉 Diagrama de Pareto",
        "💾 Exportar",
    ], label_visibility="collapsed")
    st.divider()
    st.caption("Producto de referencia: **Mango Tommy Atkins**")


# ── Header ───────────────────────────────────────────────────────────────────
st.markdown('<p class="mango-title">🥭 MangoQC</p>', unsafe_allow_html=True)
st.markdown('<p class="mango-subtitle">Control Estadístico de Procesos · Frutas, Hortalizas y Plantas Medicinales</p>', unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════════════════
# 1. DASHBOARD
# ════════════════════════════════════════════════════════════════════════════
if menu == "🏠 Dashboard":
    lotes_df = get_lotes()
    total    = len(lotes_df)
    vars_    = len(lotes_df[lotes_df["tipo_dato"] == "variable"]) if total else 0
    attrs_   = len(lotes_df[lotes_df["tipo_dato"] == "atributo"]) if total else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Lotes registrados", total)
    c2.metric("Análisis de variables", vars_)
    c3.metric("Análisis de atributos", attrs_)
    c4.metric("Producto principal", "Mango")

    st.divider()

    if total > 0:
        st.subheader("📋 Lotes registrados")
        st.dataframe(
            lotes_df[["id", "nombre_producto", "variable_nombre", "tipo_dato",
                       "analista", "fecha_hora", "num_muestras"]].rename(columns={
                "id": "ID", "nombre_producto": "Producto",
                "variable_nombre": "Variable/Atributo", "tipo_dato": "Tipo",
                "analista": "Analista", "fecha_hora": "Fecha/Hora",
                "num_muestras": "N Muestras",
            }),
            use_container_width=True, hide_index=True,
        )

        with st.expander("🗑️ Eliminar un lote"):
            lote_ids = lotes_df["id"].tolist()
            sel = st.selectbox("ID del lote a eliminar", lote_ids)
            if st.button("Eliminar lote seleccionado"):
                eliminar_lote(sel)
                st.success(f"Lote {sel} eliminado.")
                st.rerun()
    else:
        st.info("👋 Bienvenido. Comienza registrando datos en **📋 Registro de Datos**.")

        # Mini guía rápida
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("### Variables disponibles (continuas)")
            st.markdown("""
            | Variable | Unidad |
            |---|---|
            | Peso | g |
            | Diámetro ecuatorial | cm |
            | Grados Brix | °Bx |
            | pH | — |
            | Firmeza | N |
            | Longitud | cm |
            """)
        with col2:
            st.markdown("### Atributos disponibles (discretos)")
            st.markdown("""
            | Atributo | Tipo |
            |---|---|
            | Presencia de manchas | p / np |
            | Daños mecánicos | p / np |
            | Daños por plagas | c / u |
            | Frutos podridos | p / np |
            | Defectos de color | c / u |
            """)


# ════════════════════════════════════════════════════════════════════════════
# 2. REGISTRO DE DATOS
# ════════════════════════════════════════════════════════════════════════════
elif menu == "📋 Registro de Datos":
    st.subheader("📋 Registro y Trazabilidad")

    tipo_dato = st.radio("Tipo de dato", ["Variable continua", "Atributo"], horizontal=True)

    with st.form("form_trazabilidad"):
        st.markdown("#### Información de trazabilidad")
        c1, c2 = st.columns(2)
        nombre_producto  = c1.text_input("Nombre del producto", "Mango Tommy Atkins")
        analista         = c2.text_input("Nombre del analista", "")
        notas            = st.text_area("Notas / observaciones", "", height=70)

        st.markdown("#### Configuración del muestreo")
        c3, c4, c5 = st.columns(3)

        VARIABLES_MANGO = [
            "Peso (g)", "Diámetro ecuatorial (cm)", "Longitud (cm)",
            "Grados Brix (°Bx)", "pH", "Firmeza (N)", "Color (L*)",
            "Contenido de humedad (%)", "Otra…",
        ]
        ATRIBUTOS_MANGO = [
            "Presencia de manchas", "Daños mecánicos", "Daños por plagas",
            "Frutos podridos", "Defectos de color", "Contaminación por hongos",
            "Presencia de material extraño", "Otro…",
        ]

        if tipo_dato == "Variable continua":
            variable_sel = c3.selectbox("Variable a controlar", VARIABLES_MANGO)
            variable_nombre = (c3.text_input("Especifique variable", key="var_custom")
                               if variable_sel == "Otra…" else variable_sel)
            unidad          = c4.text_input("Unidad de medida", "g")
            tamanio_sg      = c5.number_input("Tamaño del subgrupo (n)", 2, 10, 5, step=1)
            num_subgrupos   = st.number_input("Número de subgrupos (≥ 25)", 25, 200, 25, step=1)
            num_muestras    = int(tamanio_sg * num_subgrupos)

            st.info(f"Total de mediciones a ingresar: **{num_muestras}** "
                    f"({num_subgrupos} subgrupos × {tamanio_sg} muestras)")

            st.markdown("#### Ingreso de datos")
            input_method = st.radio("Método de ingreso", ["Manual (tabla)", "Pegar desde Excel/CSV"], horizontal=True)

            data_input = None
            if input_method == "Manual (tabla)":
                st.markdown("Ingresa los valores separados por comas (una fila por subgrupo):")
                rows = []
                for i in range(1, int(num_subgrupos) + 1):
                    row_str = st.text_input(f"Subgrupo {i}",
                                            key=f"sg_{i}",
                                            placeholder=f"{tamanio_sg} valores separados por coma")
                    rows.append(row_str)
                data_input = rows
            else:
                csv_text = st.text_area(
                    "Pega los datos (filas = subgrupos, columnas = muestras, separados por coma o tab):",
                    height=200,
                    placeholder="Ej:\n320,318,322,319,321\n315,317,320,318,316\n…"
                )
                data_input = csv_text

            submitted = st.form_submit_button("💾 Guardar datos")

            if submitted:
                if not analista.strip():
                    st.error("Por favor ingresa el nombre del analista.")
                else:
                    lote_id = insertar_lote(
                        nombre_producto, "variable", variable_nombre, unidad,
                        analista, num_muestras, int(tamanio_sg), notas
                    )
                    errores = 0
                    if input_method == "Manual (tabla)":
                        for sg_idx, row_str in enumerate(data_input, start=1):
                            if not row_str.strip():
                                continue
                            try:
                                vals = [float(v.strip()) for v in row_str.replace(";", ",").split(",")]
                                for m_idx, val in enumerate(vals[:int(tamanio_sg)], start=1):
                                    insertar_datos_variables(lote_id, sg_idx, m_idx, val)
                            except Exception:
                                errores += 1
                    else:
                        lineas = csv_text.strip().split("\n")
                        for sg_idx, linea in enumerate(lineas, start=1):
                            try:
                                sep = "\t" if "\t" in linea else ","
                                vals = [float(v.strip()) for v in linea.split(sep)]
                                for m_idx, val in enumerate(vals[:int(tamanio_sg)], start=1):
                                    insertar_datos_variables(lote_id, sg_idx, m_idx, val)
                            except Exception:
                                errores += 1

                    if errores:
                        st.warning(f"Datos guardados con {errores} subgrupos que no pudieron procesarse.")
                    else:
                        st.success(f"✅ Datos guardados correctamente. Lote ID: **{lote_id}**")

        else:  # Atributo
            attr_sel  = c3.selectbox("Atributo a controlar", ATRIBUTOS_MANGO)
            attr_nombre = (c3.text_input("Especifique atributo", key="attr_custom")
                           if attr_sel == "Otro…" else attr_sel)
            tipo_grafico = c4.selectbox("Tipo de gráfico", ["p", "np", "c", "u"])
            num_subgrupos = c5.number_input("Número de subgrupos (≥ 25)", 25, 200, 25, step=1)
            tamanio_sg   = st.number_input("Unidades inspeccionadas por subgrupo", 5, 500, 50, step=5)
            num_muestras = int(num_subgrupos)

            st.markdown("#### Ingreso de datos de atributos")
            st.markdown("Formato: `n_inspeccionados, defectuosos` por subgrupo")
            csv_attr = st.text_area(
                "Pega los datos (una fila por subgrupo):",
                height=200,
                placeholder="Ej:\n50,3\n50,1\n50,5\n…"
            )

            submitted = st.form_submit_button("💾 Guardar datos")
            if submitted:
                if not analista.strip():
                    st.error("Ingresa el nombre del analista.")
                else:
                    lote_id = insertar_lote(
                        nombre_producto, "atributo", attr_nombre, "unidades",
                        analista, num_muestras, int(tamanio_sg), notas
                    )
                    lineas = [l for l in csv_attr.strip().split("\n") if l.strip()]
                    for sg_idx, linea in enumerate(lineas, start=1):
                        try:
                            sep = "\t" if "\t" in linea else ","
                            partes = linea.split(sep)
                            n_insp = int(float(partes[0].strip()))
                            defect = int(float(partes[1].strip()))
                            insertar_datos_atributos(lote_id, sg_idx, n_insp, defect, tipo_grafico)
                        except Exception:
                            pass
                    st.success(f"✅ Datos de atributo guardados. Lote ID: **{lote_id}**")


# ════════════════════════════════════════════════════════════════════════════
# 3. GRÁFICOS DE VARIABLES
# ════════════════════════════════════════════════════════════════════════════
elif menu == "📈 Gráficos de Variables":
    st.subheader("📈 Gráficos de Control por Variables")

    lotes = get_lotes()
    lotes_var = lotes[lotes["tipo_dato"] == "variable"]

    if lotes_var.empty:
        st.info("No hay lotes de variables registrados. Ve a **Registro de Datos**.")
    else:
        opciones = {f"ID {r.id} – {r.variable_nombre} ({r.nombre_producto})": r.id
                    for _, r in lotes_var.iterrows()}
        sel = st.selectbox("Selecciona el lote", list(opciones.keys()))
        lote_id = opciones[sel]
        lote_info = get_lote_info(lote_id)
        df_vals   = get_datos_variables(lote_id)

        if df_vals.empty:
            st.warning("El lote no tiene datos de medición.")
        else:
            n_sg = int(lote_info["tamanio_subgrupo"])
            unidad = lote_info.get("unidad", "")
            var_nombre = lote_info["variable_nombre"]

            # Métricas rápidas
            vals_all = df_vals["valor"].values
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("N total", len(vals_all))
            c2.metric("Media (X̄̄)", f"{vals_all.mean():.4f} {unidad}")
            c3.metric("Desv. estándar", f"{vals_all.std(ddof=1):.4f}")
            c4.metric("Subgrupos", df_vals["subgrupo"].nunique())

            tipo_grafico = st.selectbox("Tipo de gráfico", ["X̄ – R", "X̄ – S"])

            if tipo_grafico == "X̄ – R":
                res = calcular_xbar_r(df_vals, n_sg)
                fig = grafico_xbar_r(res, f"X̄–R · {var_nombre}", unidad)
                fc_x = res["fuera_control_X"]
                fc_r = res["fuera_control_R"]
            else:
                res = calcular_xbar_s(df_vals, n_sg)
                fig = grafico_xbar_s(res, f"X̄–S · {var_nombre}", unidad)
                fc_x = res["fuera_control_X"]
                fc_r = res.get("fuera_control_S", [])

            st.plotly_chart(fig, use_container_width=True)

            # Resumen
            c1, c2 = st.columns(2)
            with c1:
                st.markdown("**Límites gráfico X̄**")
                st.markdown(f"- UCL: `{res['UCL_X']:.4f}` {unidad}")
                st.markdown(f"- CL&nbsp;: `{res['xbar_bar']:.4f}` {unidad}")
                st.markdown(f"- LCL: `{res['LCL_X']:.4f}` {unidad}")
            with c2:
                key2 = "UCL_R" if tipo_grafico == "X̄ – R" else "UCL_S"
                key3 = "R_bar" if tipo_grafico == "X̄ – R" else "S_bar"
                key4 = "LCL_R" if tipo_grafico == "X̄ – R" else "LCL_S"
                label = "R̄" if tipo_grafico == "X̄ – R" else "S̄"
                st.markdown(f"**Límites gráfico {'R' if tipo_grafico == 'X̄ – R' else 'S'}**")
                st.markdown(f"- UCL: `{res[key2]:.4f}`")
                st.markdown(f"- CL&nbsp;: `{res[key3]:.4f}`")
                st.markdown(f"- LCL: `{res[key4]:.4f}`")

            if fc_x or fc_r:
                st.markdown(
                    f'<span class="badge-bad">⚠ Proceso FUERA de control</span> '
                    f'Subgrupos X̄: {fc_x}  |  Subgrupos dispersión: {fc_r}',
                    unsafe_allow_html=True
                )
            else:
                st.markdown('<span class="badge-ok">✔ Proceso en control estadístico</span>',
                            unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════════════════
# 4. GRÁFICOS DE ATRIBUTOS
# ════════════════════════════════════════════════════════════════════════════
elif menu == "📊 Gráficos de Atributos":
    st.subheader("📊 Gráficos de Control por Atributos")

    lotes = get_lotes()
    lotes_attr = lotes[lotes["tipo_dato"] == "atributo"]

    if lotes_attr.empty:
        st.info("No hay lotes de atributos registrados. Ve a **Registro de Datos**.")
    else:
        opciones = {f"ID {r.id} – {r.variable_nombre} ({r.nombre_producto})": r.id
                    for _, r in lotes_attr.iterrows()}
        sel = st.selectbox("Selecciona el lote", list(opciones.keys()))
        lote_id = opciones[sel]
        df_attr = get_datos_atributos(lote_id)

        if df_attr.empty:
            st.warning("Sin datos de atributos para este lote.")
        else:
            tipo = df_attr["tipo_grafico"].iloc[0]
            lote_info = get_lote_info(lote_id)

            c1, c2, c3 = st.columns(3)
            c1.metric("Tipo de gráfico", tipo.upper())
            c2.metric("Subgrupos", len(df_attr))
            c3.metric("Total defectuosos", int(df_attr["defectuosos"].sum()))

            if tipo == "p":
                res = calcular_grafico_p(df_attr)
                fig = grafico_p(res, f"Gráfico P – {lote_info['variable_nombre']}")
                pbar = res["p_bar"]
                ucl  = res["UCL"].mean()
                lcl  = res["LCL"].mean()
                fuera = [s for s, p, u, l in zip(res["sub"], res["p"], res["UCL"], res["LCL"])
                         if p > u or p < l]
            elif tipo == "np":
                res = calcular_grafico_np(df_attr)
                fig = grafico_np(res, f"Gráfico NP – {lote_info['variable_nombre']}")
                pbar = res["np_bar"]
                ucl  = res["UCL"]
                lcl  = res["LCL"]
                fuera = [s for s, v in zip(res["sub"], res["np"]) if v > ucl or v < lcl]
            elif tipo == "c":
                res = calcular_grafico_c(df_attr)
                fig = grafico_c(res, f"Gráfico C – {lote_info['variable_nombre']}")
                pbar = res["c_bar"]
                ucl  = res["UCL"]
                lcl  = res["LCL"]
                fuera = [s for s, v in zip(res["sub"], res["c"]) if v > ucl or v < lcl]
            else:  # u
                res = calcular_grafico_u(df_attr)
                fig = grafico_u(res, f"Gráfico U – {lote_info['variable_nombre']}")
                pbar = res["u_bar"]
                ucl  = res["UCL"].mean()
                lcl  = res["LCL"].mean()
                fuera = [s for s, v, u, l in zip(res["sub"], res["u"], res["UCL"], res["LCL"])
                         if v > u or v < l]

            st.plotly_chart(fig, use_container_width=True)

            if fuera:
                st.markdown(f'<span class="badge-bad">⚠ Fuera de control en subgrupos: {fuera}</span>',
                            unsafe_allow_html=True)
            else:
                st.markdown('<span class="badge-ok">✔ Proceso en control estadístico</span>',
                            unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════════════════
# 5. NORMALIDAD
# ════════════════════════════════════════════════════════════════════════════
elif menu == "🔔 Normalidad":
    st.subheader("🔔 Pruebas de Normalidad")

    lotes = get_lotes()
    lotes_var = lotes[lotes["tipo_dato"] == "variable"]

    if lotes_var.empty:
        st.info("Registra datos de variables primero.")
    else:
        opciones = {f"ID {r.id} – {r.variable_nombre}": r.id for _, r in lotes_var.iterrows()}
        sel = st.selectbox("Selecciona el lote", list(opciones.keys()))
        lote_id = opciones[sel]
        lote_info = get_lote_info(lote_id)
        df_vals = get_datos_variables(lote_id)

        if df_vals.empty:
            st.warning("Sin datos.")
        else:
            res = prueba_normalidad(df_vals)
            fig = grafico_normalidad(res, lote_info["variable_nombre"])
            st.plotly_chart(fig, use_container_width=True)

            c1, c2, c3, c4 = st.columns(4)
            c1.metric("N", res["n"])
            c2.metric("Media", f"{res['media']:.4f}")
            c3.metric("Desv. estándar", f"{res['desv_std']:.4f}")
            c4.metric("Estadístico Shapiro-Wilk", f"{res['shapiro_stat']:.4f}")

            st.divider()

            col1, col2 = st.columns(2)
            with col1:
                st.markdown("#### Shapiro-Wilk")
                st.markdown(f"- Estadístico W: `{res['shapiro_stat']:.4f}`")
                st.markdown(f"- p-valor: `{res['shapiro_p']:.4f}`")
                if res["shapiro_normal"]:
                    st.markdown('<span class="badge-ok">✔ Datos normales (p > 0.05)</span>',
                                unsafe_allow_html=True)
                else:
                    st.markdown('<span class="badge-bad">✘ No normalidad (p ≤ 0.05)</span>',
                                unsafe_allow_html=True)
            with col2:
                st.markdown("#### Anderson-Darling")
                st.markdown(f"- Estadístico A²: `{res['anderson_stat']:.4f}`")
                st.markdown(f"- Valor crítico 5%: `{res['anderson_critico_5']:.4f}`")
                if res["anderson_normal"]:
                    st.markdown('<span class="badge-ok">✔ Datos normales (A² < crítico)</span>',
                                unsafe_allow_html=True)
                else:
                    st.markdown('<span class="badge-bad">✘ No normalidad (A² ≥ crítico)</span>',
                                unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════════════════
# 6. ESTADÍSTICAS DESCRIPTIVAS
# ════════════════════════════════════════════════════════════════════════════
elif menu == "📐 Estadísticas Descriptivas":
    st.subheader("📐 Estadísticas Descriptivas")

    lotes = get_lotes()
    lotes_var = lotes[lotes["tipo_dato"] == "variable"]

    if lotes_var.empty:
        st.info("Registra datos de variables primero.")
    else:
        opciones = {f"ID {r.id} – {r.variable_nombre}": r.id for _, r in lotes_var.iterrows()}
        sel = st.selectbox("Selecciona el lote", list(opciones.keys()))
        lote_id = opciones[sel]
        lote_info = get_lote_info(lote_id)
        df_vals = get_datos_variables(lote_id)

        if df_vals.empty:
            st.warning("Sin datos.")
        else:
            ed = estadisticas_descriptivas(df_vals)
            unidad = lote_info.get("unidad", "")
            var_nombre = lote_info["variable_nombre"]

            fig = grafico_descriptivo(ed, var_nombre, unidad)
            st.plotly_chart(fig, use_container_width=True)

            st.divider()
            st.markdown("#### Tabla de estadísticas")

            col1, col2, col3 = st.columns(3)
            with col1:
                st.markdown("**Tendencia central**")
                st.markdown(f"- Media (X̄): `{ed['media']:.4f}` {unidad}")
                st.markdown(f"- Mediana: `{ed['mediana']:.4f}` {unidad}")
                st.markdown(f"- Moda: `{ed['moda']:.4f}` {unidad}")
                st.markdown(f"- IC 95% inf: `{ed['ic_inf_95']:.4f}`")
                st.markdown(f"- IC 95% sup: `{ed['ic_sup_95']:.4f}`")

            with col2:
                st.markdown("**Dispersión**")
                st.markdown(f"- Desv. estándar (S): `{ed['desv_std']:.4f}`")
                st.markdown(f"- Varianza (S²): `{ed['varianza']:.4f}`")
                st.markdown(f"- CV: `{ed['cv_pct']:.2f}%`")
                st.markdown(f"- Rango: `{ed['rango']:.4f}`")
                st.markdown(f"- Error estándar: `{ed['error_std']:.4f}`")

            with col3:
                st.markdown("**Forma y percentiles**")
                st.markdown(f"- Asimetría: `{ed['asimetria']:.4f}`")
                st.markdown(f"- Curtosis (exceso): `{ed['curtosis']:.4f}`")
                st.markdown(f"- Q1 (25%): `{ed['q1']:.4f}`")
                st.markdown(f"- Q3 (75%): `{ed['q3']:.4f}`")
                st.markdown(f"- IQR: `{ed['iqr']:.4f}`")

            st.divider()
            # Interpretación automática
            st.markdown("#### Interpretación automática")
            asim = ed["asimetria"]
            kurt = ed["curtosis"]
            cv   = ed["cv_pct"]

            if abs(asim) < 0.5:
                st.markdown(f'<span class="badge-ok">Distribución aproximadamente simétrica (asimetría={asim:.3f})</span>', unsafe_allow_html=True)
            elif asim > 0:
                st.markdown(f'<span class="badge-warn">Distribución sesgada a la derecha (asimetría={asim:.3f}) — cola hacia valores altos</span>', unsafe_allow_html=True)
            else:
                st.markdown(f'<span class="badge-warn">Distribución sesgada a la izquierda (asimetría={asim:.3f}) — cola hacia valores bajos</span>', unsafe_allow_html=True)

            if abs(kurt) < 0.5:
                st.markdown(f'<span class="badge-ok">Curtosis normal (mesocúrtica, exceso={kurt:.3f})</span>', unsafe_allow_html=True)
            elif kurt > 0:
                st.markdown(f'<span class="badge-warn">Distribución leptocúrtica (curtosis={kurt:.3f}) — colas pesadas, más valores extremos de lo normal</span>', unsafe_allow_html=True)
            else:
                st.markdown(f'<span class="badge-ok">Distribución platicúrtica (curtosis={kurt:.3f}) — colas ligeras</span>', unsafe_allow_html=True)

            if cv < 5:
                st.markdown(f'<span class="badge-ok">Variabilidad muy baja (CV={cv:.1f}%) — proceso muy homogéneo</span>', unsafe_allow_html=True)
            elif cv < 15:
                st.markdown(f'<span class="badge-ok">Variabilidad aceptable (CV={cv:.1f}%)</span>', unsafe_allow_html=True)
            else:
                st.markdown(f'<span class="badge-bad">Variabilidad alta (CV={cv:.1f}%) — revisar causas de dispersión</span>', unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════════════════
# 7. DATOS ATÍPICOS
# ════════════════════════════════════════════════════════════════════════════
elif menu == "🔍 Datos Atípicos":
    st.subheader("🔍 Detección de Datos Atípicos (Outliers)")
    st.markdown("Se aplican tres métodos complementarios: **IQR (Tukey)**, **Z-score** y **Test de Grubbs**.")

    lotes = get_lotes()
    lotes_var = lotes[lotes["tipo_dato"] == "variable"]

    if lotes_var.empty:
        st.info("Registra datos de variables primero.")
    else:
        opciones = {f"ID {r.id} – {r.variable_nombre}": r.id for _, r in lotes_var.iterrows()}
        sel = st.selectbox("Selecciona el lote", list(opciones.keys()))
        lote_id = opciones[sel]
        lote_info = get_lote_info(lote_id)
        df_vals = get_datos_variables(lote_id)

        if df_vals.empty:
            st.warning("Sin datos.")
        else:
            unidad = lote_info.get("unidad", "")
            var_nombre = lote_info["variable_nombre"]
            res = detectar_outliers(df_vals)

            fig = grafico_outliers(res, var_nombre, unidad)
            st.plotly_chart(fig, use_container_width=True)

            st.divider()
            col1, col2, col3 = st.columns(3)

            # ── Método 1: IQR ──────────────────────────────────────────────
            with col1:
                st.markdown("#### 📦 Método IQR (Tukey)")
                st.markdown(f"- Q1: `{res['q1']:.4f}`")
                st.markdown(f"- Q3: `{res['q3']:.4f}`")
                st.markdown(f"- IQR: `{res['iqr']:.4f}`")
                st.markdown(f"- Límite inf (1.5 x IQR): `{res['lim_inf_iqr']:.4f}`")
                st.markdown(f"- Límite sup (1.5 x IQR): `{res['lim_sup_iqr']:.4f}`")
                if res["outliers_iqr"]:
                    st.error(f"Outliers detectados: {len(res['outliers_iqr'])}")
                    for o in res["outliers_iqr"]:
                        tipo_limpio = o['tipo'].replace("×", "x")
                        st.markdown(f"  - Obs. {o['indice']}: `{o['valor']}` — {tipo_limpio}")
                else:
                    st.success("Sin outliers por IQR")

            # ── Método 2: Z-score ──────────────────────────────────────────
            with col2:
                st.markdown("#### 📏 Método Z-score")
                st.markdown(f"- Media: `{res['media']:.4f}`")
                st.markdown(f"- Desv. estándar: `{res['std']:.4f}`")
                st.markdown("- Umbral: `|z| > 3`")
                if res["outliers_z"]:
                    st.error(f"Outliers detectados: {len(res['outliers_z'])}")
                    for o in res["outliers_z"]:
                        st.markdown(f"  - Obs. {o['indice']}: `{o['valor']}` (z=`{o['z_score']}`)")
                else:
                    st.success("Sin outliers por Z-score")

            # ── Método 3: Grubbs ───────────────────────────────────────────
            with col3:
                st.markdown("#### 🔬 Test de Grubbs (alfa=5%)")
                st.markdown(f"- N: `{res['n']}`")
                st.markdown(f"- Estadístico G: `{res['G_stat']}`")
                st.markdown(f"- Valor critico G: `{res['G_crit']}`")
                st.markdown(f"- Valor mas extremo: `{res['valor_extremo']:.4f}`")
                if res["grubbs_outlier"]:
                    st.error(f"Outlier significativo (G={res['G_stat']} > Gcrit={res['G_crit']})")
                else:
                    st.success(f"Sin outlier significativo (G={res['G_stat']} <= Gcrit={res['G_crit']})")

            st.divider()
            st.markdown("#### ¿Qué hacer con los outliers detectados?")
            st.markdown("""
            1. **Verificar el dato**: ¿fue un error de medición o registro?
            2. **Si es error** → corregir o eliminar y volver a calcular los gráficos de control.
            3. **Si es real** → investigar la causa asignable (lote diferente, equipo descalibrado, condición ambiental).
            4. **Documentar** la decisión tomada en las notas de trazabilidad.
            """)


# ════════════════════════════════════════════════════════════════════════════
# 8. REGLAS WESTERN ELECTRIC
# ════════════════════════════════════════════════════════════════════════════
elif menu == "⚡ Reglas Western Electric":
    st.subheader("⚡ Reglas de Western Electric (Nelson)")
    st.markdown("Detecta patrones de inestabilidad más allá de los límites de control.")

    lotes = get_lotes()
    lotes_var = lotes[lotes["tipo_dato"] == "variable"]

    if lotes_var.empty:
        st.info("Registra datos de variables primero.")
    else:
        opciones = {f"ID {r.id} – {r.variable_nombre}": r.id for _, r in lotes_var.iterrows()}
        sel = st.selectbox("Selecciona el lote", list(opciones.keys()))
        lote_id = opciones[sel]
        lote_info = get_lote_info(lote_id)
        df_vals = get_datos_variables(lote_id)

        if df_vals.empty:
            st.warning("Sin datos.")
        else:
            n_sg = int(lote_info["tamanio_subgrupo"])
            unidad = lote_info.get("unidad", "")
            var_nombre = lote_info["variable_nombre"]

            from modules.control_variables import calcular_xbar_r
            res_r = calcular_xbar_r(df_vals, n_sg)

            xbar   = res_r["xbar"].values
            cl     = res_r["xbar_bar"]
            ucl    = res_r["UCL_X"]
            lcl    = res_r["LCL_X"]

            violaciones = reglas_western_electric(xbar, cl, ucl, lcl)

            fig = grafico_western_electric(
                xbar, cl, ucl, lcl, violaciones,
                f"Western Electric – {var_nombre}", unidad
            )
            st.plotly_chart(fig, use_container_width=True)

            st.divider()
            st.markdown("#### Resumen de reglas evaluadas")

            TODAS_REGLAS = [
                (1, "1 punto fuera de ±3σ",                        "alta"),
                (2, "9 puntos consecutivos al mismo lado de CL",   "alta"),
                (3, "6 puntos en tendencia continua",               "media"),
                (4, "14 puntos alternando arriba-abajo (zigzag)",   "media"),
                (5, "2 de 3 puntos más allá de ±2σ (mismo lado)",  "media"),
                (6, "4 de 5 puntos más allá de ±1σ (mismo lado)",  "baja"),
                (7, "15 puntos dentro de ±1σ (estratificación)",   "baja"),
                (8, "8 puntos fuera de ±1σ (ambos lados)",         "media"),
            ]

            reglas_violadas = {v["regla"]: v for v in violaciones}

            for num, desc, gravedad in TODAS_REGLAS:
                if num in reglas_violadas:
                    v = reglas_violadas[num]
                    badge = "badge-bad" if gravedad == "alta" else "badge-warn"
                    sgs = v["subgrupos"][:10]
                    mas = f" … (+{len(v['subgrupos'])-10} más)" if len(v['subgrupos']) > 10 else ""
                    st.markdown(
                        f'<span class="{badge}">⚡ Regla {num}: {desc}</span> '
                        f'— Subgrupos: {sgs}{mas}',
                        unsafe_allow_html=True
                    )
                else:
                    st.markdown(
                        f'<span class="badge-ok">✔ Regla {num}: {desc} — Sin violaciones</span>',
                        unsafe_allow_html=True
                    )

            if violaciones:
                st.divider()
                st.markdown("#### Interpretación de causas probables")
                for v in violaciones:
                    causas = {
                        1: "Causa asignable inmediata: equipo descalibrado, cambio de materia prima, operario diferente.",
                        2: "Sesgo sistemático: cambio en proveedor, desgaste gradual de equipo, turno diferente.",
                        3: "Tendencia: deterioro progresivo del proceso, temperatura ambiental creciente.",
                        4: "Patrón zigzag: mezcla de dos fuentes (dos operarios, dos máquinas alternadas).",
                        5: "Inicio de desplazamiento de la media: intervenir antes de que empeore.",
                        6: "Desplazamiento moderado de la media.",
                        7: "Estratificación: los datos podrían venir de subgrupos no representativos.",
                        8: "Mezcla de dos poblaciones dentro del mismo subgrupo.",
                    }
                    st.markdown(f"**Regla {v['regla']}:** {causas.get(v['regla'], '')}")
            else:
                st.markdown('<span class="badge-ok">✔ El proceso no viola ninguna de las 8 reglas de Western Electric</span>', unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════════════════
# (old 6→9) CAPACIDAD DEL PROCESO
# ════════════════════════════════════════════════════════════════════════════
elif menu == "⚙️ Capacidad del Proceso":
    st.subheader("⚙️ Índices de Capacidad del Proceso")
    st.markdown("Ingresa las **especificaciones técnicas** del proceso para calcular Cp, Cpk, Pp y Ppk.")

    lotes = get_lotes()
    lotes_var = lotes[lotes["tipo_dato"] == "variable"]

    if lotes_var.empty:
        st.info("Registra datos de variables primero.")
    else:
        opciones = {f"ID {r.id} – {r.variable_nombre}": r.id for _, r in lotes_var.iterrows()}
        sel = st.selectbox("Selecciona el lote", list(opciones.keys()))
        lote_id = opciones[sel]
        lote_info = get_lote_info(lote_id)
        df_vals = get_datos_variables(lote_id)

        if df_vals.empty:
            st.warning("Sin datos.")
        else:
            vals = df_vals["valor"].values
            col1, col2 = st.columns(2)
            lsl = col1.number_input("LSL – Límite Inferior de Especificación",
                                    value=float(round(vals.mean() - 3*vals.std(ddof=1), 2)))
            usl = col2.number_input("USL – Límite Superior de Especificación",
                                    value=float(round(vals.mean() + 3*vals.std(ddof=1), 2)))

            if st.button("Calcular capacidad"):
                n_sg = int(lote_info["tamanio_subgrupo"])
                res = calcular_capacidad(df_vals, lsl, usl, n_sg)
                fig = grafico_capacidad(res, lote_info["variable_nombre"], lote_info.get("unidad",""))
                st.plotly_chart(fig, use_container_width=True)

                c1, c2, c3, c4 = st.columns(4)
                c1.metric("Cp",  f"{res['Cp']:.3f}")
                c2.metric("Cpk", f"{res['Cpk']:.3f}")
                c3.metric("Pp",  f"{res['Pp']:.3f}")
                c4.metric("Ppk", f"{res['Ppk']:.3f}")

                def interpreta(val, nombre):
                    if val >= 1.67:
                        return f'<span class="badge-ok">{nombre}={val:.3f} – Proceso capaz (excelente)</span>'
                    elif val >= 1.33:
                        return f'<span class="badge-ok">{nombre}={val:.3f} – Proceso capaz</span>'
                    elif val >= 1.00:
                        return f'<span class="badge-warn">{nombre}={val:.3f} – Apenas capaz</span>'
                    else:
                        return f'<span class="badge-bad">{nombre}={val:.3f} – Proceso NO capaz</span>'

                st.markdown(interpreta(res["Cp"],  "Cp"),  unsafe_allow_html=True)
                st.markdown(interpreta(res["Cpk"], "Cpk"), unsafe_allow_html=True)
                st.markdown(interpreta(res["Pp"],  "Pp"),  unsafe_allow_html=True)
                st.markdown(interpreta(res["Ppk"], "Ppk"), unsafe_allow_html=True)

                st.divider()
                st.markdown("**Detalles del cálculo**")
                dcol1, dcol2 = st.columns(2)
                dcol1.markdown(f"""
                - Media: `{res['media']:.4f}`
                - σ total: `{res['std_total']:.4f}`
                - σ dentro: `{res['sigma_dentro']:.4f}`
                """)
                dcol2.markdown(f"""
                - Cpu: `{res['Cpu']:.4f}`  
                - Cpl: `{res['Cpl']:.4f}`
                - Ppu: `{res['Ppu']:.4f}`  
                - Ppl: `{res['Ppl']:.4f}`
                """)


# ════════════════════════════════════════════════════════════════════════════
# 7. DIAGRAMA DE PARETO
# ════════════════════════════════════════════════════════════════════════════
elif menu == "📉 Diagrama de Pareto":
    st.subheader("📉 Diagrama de Pareto")
    st.markdown("Identifica los defectos más frecuentes para priorizar acciones de mejora.")

    metodo = st.radio("Fuente de datos", ["Ingresar manualmente", "Desde lote registrado"], horizontal=True)

    if metodo == "Ingresar manualmente":
        st.markdown("Ingresa las categorías y frecuencias:")
        n_cats = st.number_input("Número de categorías", 2, 20, 6, step=1)

        DEFECTOS_DEFAULT = [
            "Manchas superficiales", "Daños mecánicos", "Daños por plagas",
            "Pudrición", "Defectos de color", "Material extraño",
            "Contaminación por hongos", "Forma irregular",
        ]

        categorias, frecuencias = [], []
        cols = st.columns(2)
        for i in range(int(n_cats)):
            default_cat = DEFECTOS_DEFAULT[i] if i < len(DEFECTOS_DEFAULT) else f"Defecto {i+1}"
            cat  = cols[0].text_input(f"Categoría {i+1}", default_cat, key=f"cat_{i}")
            freq = cols[1].number_input(f"Frecuencia {i+1}", 0, 9999, 10, key=f"freq_{i}")
            categorias.append(cat)
            frecuencias.append(freq)

        if st.button("Generar Pareto"):
            fig = grafico_pareto(categorias, frecuencias,
                                 "Diagrama de Pareto – Defectos en Mango")
            st.plotly_chart(fig, use_container_width=True)
            total = sum(frecuencias)
            df_p = pd.DataFrame({"Categoría": categorias, "Frecuencia": frecuencias})
            df_p = df_p.sort_values("Frecuencia", ascending=False)
            df_p["% Relativo"] = (df_p["Frecuencia"] / total * 100).round(2)
            df_p["% Acumulado"] = df_p["% Relativo"].cumsum().round(2)
            st.dataframe(df_p, use_container_width=True, hide_index=True)

    else:
        lotes = get_lotes()
        lotes_attr = lotes[lotes["tipo_dato"] == "atributo"]
        if lotes_attr.empty:
            st.info("No hay lotes de atributos registrados.")
        else:
            opciones = {f"ID {r.id} – {r.variable_nombre}": r.id for _, r in lotes_attr.iterrows()}
            sel_ids = st.multiselect("Selecciona lotes para comparar", list(opciones.keys()))
            if sel_ids and st.button("Generar Pareto"):
                categorias, frecuencias = [], []
                for s in sel_ids:
                    lid = opciones[s]
                    df_attr = get_datos_atributos(lid)
                    info    = get_lote_info(lid)
                    categorias.append(info["variable_nombre"])
                    frecuencias.append(int(df_attr["defectuosos"].sum()))
                fig = grafico_pareto(categorias, frecuencias, "Pareto – Comparación de atributos")
                st.plotly_chart(fig, use_container_width=True)


# ════════════════════════════════════════════════════════════════════════════
# 8. EXPORTAR
# ════════════════════════════════════════════════════════════════════════════
elif menu == "💾 Exportar":
    st.subheader("💾 Exportar Resultados")
    st.markdown("Descarga los datos y resultados estadísticos en formato Excel.")

    lotes = get_lotes()
    if lotes.empty:
        st.info("No hay lotes registrados aún.")
    else:
        opciones = {f"ID {r.id} – {r.variable_nombre} ({r.nombre_producto})": r.id
                    for _, r in lotes.iterrows()}
        sel = st.selectbox("Selecciona el lote a exportar", list(opciones.keys()))
        lote_id = opciones[sel]
        lote_info = get_lote_info(lote_id)
        info_dict = dict(lote_info)

        if lote_info["tipo_dato"] == "variable":
            df_datos = get_datos_variables(lote_id)
            df_pivot = df_datos.pivot_table(
                index="subgrupo", columns="muestra", values="valor", aggfunc="first"
            ).reset_index()
            df_pivot.columns = ["Subgrupo"] + [f"Muestra_{c}" for c in df_pivot.columns[1:]]

            n_sg = int(lote_info["tamanio_subgrupo"])
            res_r = calcular_xbar_r(df_datos, n_sg)
            norm  = prueba_normalidad(df_datos)
            resultados = {
                "X̄̄ (Gran media)": res_r["xbar_bar"],
                "R̄ (Rango medio)": res_r["R_bar"],
                "UCL_X": res_r["UCL_X"],
                "LCL_X": res_r["LCL_X"],
                "UCL_R": res_r["UCL_R"],
                "LCL_R": res_r["LCL_R"],
                "Shapiro-Wilk p": norm["shapiro_p"],
                "Shapiro-Wilk W": norm["shapiro_stat"],
                "Anderson-Darling A²": norm["anderson_stat"],
            }
            excel_bytes = exportar_excel(info_dict, df_pivot, resultados, "variable")
        else:
            df_datos = get_datos_atributos(lote_id)
            resultados = {
                "Total inspeccionados": int(df_datos["n_inspeccionados"].sum()),
                "Total defectuosos": int(df_datos["defectuosos"].sum()),
                "Proporción media": float(df_datos["defectuosos"].sum() / df_datos["n_inspeccionados"].sum()),
            }
            excel_bytes = exportar_excel(info_dict, df_datos, resultados, "atributo")

        nombre_archivo = f"MangoQC_Lote{lote_id}_{lote_info['variable_nombre'].replace(' ','_')}.xlsx"

        st.download_button(
            label="📥 Descargar Excel",
            data=excel_bytes,
            file_name=nombre_archivo,
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

        st.success(f"Archivo listo: `{nombre_archivo}`")
        st.markdown("**Contenido del archivo:**")
        st.markdown("- Hoja 1: Trazabilidad del lote")
        st.markdown("- Hoja 2: Datos de medición")
        st.markdown("- Hoja 3: Resultados estadísticos")
