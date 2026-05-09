# 🥭 MangoQC – Manual de Usuario

**Control Estadístico de Calidad · Universidad del Magdalena 2026**

---

## 1. Instalación local

### Requisitos previos
- Python 3.10 o superior
- pip (gestor de paquetes)

### Pasos

```bash
# 1. Clona o descarga el proyecto
cd mango_qc

# 2. Instala las dependencias
pip install -r requirements.txt

# 3. Ejecuta la aplicación
streamlit run app.py
```

La app abrirá automáticamente en `http://localhost:8501`

---

## 2. Despliegue gratuito en Streamlit Cloud

1. Sube el proyecto a un repositorio de GitHub (público o privado).
2. Entra a [share.streamlit.io](https://share.streamlit.io) y conéctalo.
3. Selecciona `app.py` como punto de entrada.
4. Click en **Deploy** — obtienes un enlace público gratis.

---

## 3. Módulos de la aplicación

### 🏠 Dashboard
Vista general con métricas de lotes registrados, tabla de todos los análisis y opción para eliminar lotes.

### 📋 Registro de Datos
**Paso 1:** Selecciona el tipo de dato (Variable continua / Atributo).

**Paso 2:** Completa la trazabilidad:
- Nombre del producto
- Nombre del analista
- Notas adicionales

**Paso 3:** Configura el muestreo:
- Variable a controlar (Peso, Brix, pH, etc.)
- Tamaño del subgrupo (n = 2 a 10)
- Número de subgrupos (mínimo 25)

**Paso 4:** Ingresa los datos:
- *Manual*: ingresa cada subgrupo como valores separados por coma  
  Ejemplo: `320, 318, 322, 319, 321`
- *Pegar desde Excel*: copia y pega directamente desde tu hoja de cálculo

Para **atributos**, usa el formato `n_inspeccionados, defectuosos` por fila:
```
50, 3
50, 1
50, 5
```

### 📈 Gráficos de Variables
Selecciona un lote y el tipo de gráfico:
- **X̄ – R**: recomendado para n ≤ 10 (más común)
- **X̄ – S**: recomendado para n > 6

Los puntos marcados con **×** rojo están fuera de los límites de control.

### 📊 Gráficos de Atributos
| Gráfico | Cuándo usarlo |
|---------|--------------|
| **p** | Proporción defectuosa, n variable |
| **np** | Número defectuoso, n fijo |
| **c** | Número de defectos, área constante |
| **u** | Defectos por unidad, área variable |

### 🔔 Normalidad
Pruebas automáticas:
- **Shapiro-Wilk**: si p > 0.05 → normalidad aceptada
- **Anderson-Darling**: si A² < valor crítico → normalidad aceptada

Incluye histograma con curva normal superpuesta y gráfico Q-Q.

### ⚙️ Capacidad del Proceso
Ingresa LSL (límite inferior) y USL (límite superior) de especificación.

| Índice | Valor | Interpretación |
|--------|-------|----------------|
| Cp, Cpk | ≥ 1.67 | Proceso excelente |
| Cp, Cpk | ≥ 1.33 | Proceso capaz |
| Cp, Cpk | ≥ 1.00 | Apenas capaz |
| Cp, Cpk | < 1.00 | Proceso NO capaz |

### 📉 Diagrama de Pareto
Ingresa categorías de defectos y sus frecuencias. La línea amarilla del 80% permite identificar los defectos vitales (regla 80/20).

### 💾 Exportar
Descarga un archivo Excel con:
- Hoja de trazabilidad
- Datos de medición
- Resultados estadísticos

---

## 4. Variables de referencia para Mango Tommy Atkins

| Variable | Rango normal | Unidad |
|----------|-------------|--------|
| Peso | 300 – 600 | g |
| Diámetro ecuatorial | 8 – 14 | cm |
| Grados Brix (madurez) | 12 – 20 | °Bx |
| pH | 3.5 – 5.0 | — |
| Firmeza (cosecha) | 40 – 80 | N |

---

## 5. Solución de problemas frecuentes

| Problema | Solución |
|----------|---------|
| Error al instalar dependencias | Verifica tener Python ≥ 3.10 |
| La app no abre | Ejecuta `streamlit run app.py` desde la carpeta del proyecto |
| Datos no aparecen en gráficos | Verifica que el lote tenga al menos 25 subgrupos completos |
| Error de cálculo Cp | Los valores LSL y USL deben ser diferentes y LSL < USL |
