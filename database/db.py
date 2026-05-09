import sqlite3
import pandas as pd
from datetime import datetime
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "mango_qc.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_connection()
    c = conn.cursor()

    # Trazabilidad / lotes
    c.execute("""
        CREATE TABLE IF NOT EXISTS lotes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre_producto TEXT NOT NULL,
            tipo_dato TEXT NOT NULL,           -- 'variable' o 'atributo'
            variable_nombre TEXT NOT NULL,
            unidad TEXT,
            analista TEXT NOT NULL,
            fecha_hora TEXT NOT NULL,
            num_muestras INTEGER NOT NULL,
            tamanio_subgrupo INTEGER NOT NULL,
            notas TEXT
        )
    """)

    # Datos de variables continuas
    c.execute("""
        CREATE TABLE IF NOT EXISTS datos_variables (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lote_id INTEGER NOT NULL,
            subgrupo INTEGER NOT NULL,
            muestra INTEGER NOT NULL,
            valor REAL NOT NULL,
            FOREIGN KEY (lote_id) REFERENCES lotes(id)
        )
    """)

    # Datos de atributos
    c.execute("""
        CREATE TABLE IF NOT EXISTS datos_atributos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lote_id INTEGER NOT NULL,
            subgrupo INTEGER NOT NULL,
            n_inspeccionados INTEGER NOT NULL,
            defectuosos INTEGER NOT NULL,
            tipo_grafico TEXT NOT NULL,       -- p, np, c, u
            FOREIGN KEY (lote_id) REFERENCES lotes(id)
        )
    """)

    conn.commit()
    conn.close()


def insertar_lote(nombre_producto, tipo_dato, variable_nombre, unidad,
                  analista, num_muestras, tamanio_subgrupo, notas=""):
    conn = get_connection()
    c = conn.cursor()
    fecha_hora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute("""
        INSERT INTO lotes (nombre_producto, tipo_dato, variable_nombre, unidad,
                           analista, fecha_hora, num_muestras, tamanio_subgrupo, notas)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (nombre_producto, tipo_dato, variable_nombre, unidad,
          analista, fecha_hora, num_muestras, tamanio_subgrupo, notas))
    lote_id = c.lastrowid
    conn.commit()
    conn.close()
    return lote_id


def insertar_datos_variables(lote_id, subgrupo, muestra, valor):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        INSERT INTO datos_variables (lote_id, subgrupo, muestra, valor)
        VALUES (?, ?, ?, ?)
    """, (lote_id, subgrupo, muestra, valor))
    conn.commit()
    conn.close()


def insertar_datos_atributos(lote_id, subgrupo, n_inspeccionados, defectuosos, tipo_grafico):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        INSERT INTO datos_atributos (lote_id, subgrupo, n_inspeccionados, defectuosos, tipo_grafico)
        VALUES (?, ?, ?, ?, ?)
    """, (lote_id, subgrupo, n_inspeccionados, defectuosos, tipo_grafico))
    conn.commit()
    conn.close()


def get_lotes():
    conn = get_connection()
    df = pd.read_sql("SELECT * FROM lotes ORDER BY id DESC", conn)
    conn.close()
    return df


def get_datos_variables(lote_id):
    conn = get_connection()
    df = pd.read_sql(
        "SELECT * FROM datos_variables WHERE lote_id=? ORDER BY subgrupo, muestra",
        conn, params=(lote_id,))
    conn.close()
    return df


def get_datos_atributos(lote_id):
    conn = get_connection()
    df = pd.read_sql(
        "SELECT * FROM datos_atributos WHERE lote_id=? ORDER BY subgrupo",
        conn, params=(lote_id,))
    conn.close()
    return df


def get_lote_info(lote_id):
    conn = get_connection()
    df = pd.read_sql("SELECT * FROM lotes WHERE id=?", conn, params=(lote_id,))
    conn.close()
    return df.iloc[0] if not df.empty else None


def eliminar_lote(lote_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM datos_variables WHERE lote_id=?", (lote_id,))
    c.execute("DELETE FROM datos_atributos WHERE lote_id=?", (lote_id,))
    c.execute("DELETE FROM lotes WHERE id=?", (lote_id,))
    conn.commit()
    conn.close()
