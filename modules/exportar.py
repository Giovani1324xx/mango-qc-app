import io
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils.dataframe import dataframe_to_rows
from openpyxl.chart import BarChart, Reference


HEADER_FILL   = PatternFill("solid", fgColor="1A237E")
HEADER_FONT   = Font(color="FFFFFF", bold=True)
ACCENT_FILL   = PatternFill("solid", fgColor="F5A623")
ACCENT_FONT   = Font(color="1A1A2E", bold=True)
ALT_FILL      = PatternFill("solid", fgColor="E8EAF6")
CENTER        = Alignment(horizontal="center", vertical="center")
THIN          = Border(
    left=Side(style="thin"), right=Side(style="thin"),
    top=Side(style="thin"), bottom=Side(style="thin"),
)


def _apply_header(ws, row, cols):
    for cell in ws[row][: cols]:
        cell.fill   = HEADER_FILL
        cell.font   = HEADER_FONT
        cell.alignment = CENTER
        cell.border = THIN


def _apply_data(ws, start_row, end_row, cols):
    for i, row in enumerate(ws.iter_rows(min_row=start_row, max_row=end_row, max_col=cols)):
        fill = ALT_FILL if i % 2 == 0 else PatternFill()
        for cell in row:
            cell.fill      = fill
            cell.alignment = CENTER
            cell.border    = THIN


def exportar_excel(lote_info, df_datos, resultados, tipo="variable"):
    wb = Workbook()

    # ── Hoja 1: Trazabilidad ─────────────────────────────────────────────────
    ws_info = wb.active
    ws_info.title = "Trazabilidad"
    ws_info.column_dimensions["A"].width = 28
    ws_info.column_dimensions["B"].width = 35

    encabezados = [
        ("Producto", lote_info.get("nombre_producto", "")),
        ("Variable / Atributo", lote_info.get("variable_nombre", "")),
        ("Unidad", lote_info.get("unidad", "")),
        ("Analista", lote_info.get("analista", "")),
        ("Fecha y hora", lote_info.get("fecha_hora", "")),
        ("Nº muestras", lote_info.get("num_muestras", "")),
        ("Tamaño subgrupo", lote_info.get("tamanio_subgrupo", "")),
        ("Notas", lote_info.get("notas", "")),
    ]
    ws_info.append(["Campo", "Valor"])
    _apply_header(ws_info, 1, 2)
    for campo, valor in encabezados:
        ws_info.append([campo, str(valor)])
    _apply_data(ws_info, 2, len(encabezados) + 1, 2)

    # Logo / título
    ws_info["D1"] = "MangoQC – Control Estadístico de Calidad"
    ws_info["D1"].font = Font(bold=True, size=14, color="F5A623")

    # ── Hoja 2: Datos ────────────────────────────────────────────────────────
    ws_data = wb.create_sheet("Datos")
    for r in dataframe_to_rows(df_datos, index=False, header=True):
        ws_data.append(r)
    _apply_header(ws_data, 1, len(df_datos.columns))
    _apply_data(ws_data, 2, len(df_datos) + 1, len(df_datos.columns))
    for col in ws_data.columns:
        ws_data.column_dimensions[col[0].column_letter].width = 16

    # ── Hoja 3: Resultados estadísticos ─────────────────────────────────────
    ws_res = wb.create_sheet("Resultados")
    ws_res.column_dimensions["A"].width = 30
    ws_res.column_dimensions["B"].width = 20

    ws_res.append(["Parámetro", "Valor"])
    _apply_header(ws_res, 1, 2)

    row_idx = 2
    for k, v in resultados.items():
        if isinstance(v, (int, float)):
            ws_res.append([k, round(v, 6)])
        elif isinstance(v, str):
            ws_res.append([k, v])
        else:
            continue
        row_idx += 1

    _apply_data(ws_res, 2, row_idx, 2)

    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    return output
