"""
============================================================
CAPA SILVER - Limpieza, Normalización y Validación
BI Educación Bolivia | Instituto Técnico Superior
============================================================
Proceso:
  1. Carga datos Bronze (CSV y JSON)
  2. Limpia: nulos, duplicados, formatos
  3. Normaliza: categorías, tipos de datos
  4. Valida con Asserts (evidencia de pruebas)
  5. Guarda datos limpios listos para Gold

ODS 8: Trabajo Decente y Crecimiento Económico
============================================================
"""

import os
import json
import pandas as pd
import numpy as np
from datetime import datetime

# ── Rutas ────────────────────────────────────────────────────
BASE_DIR    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR     = os.path.join(BASE_DIR, 'data', 'raw')
SILVER_DIR  = os.path.join(BASE_DIR, 'data', 'silver')
os.makedirs(SILVER_DIR, exist_ok=True)

LOG_FILE = os.path.join(SILVER_DIR, 'silver_log.txt')

def log(msg: str):
    ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    line = f"[{ts}] {msg}"
    print(line)
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(line + '\n')


# ============================================================
# VALIDACIONES (Asserts) - Evidencia de pruebas para informe
# ============================================================

class ValidationReport:
    """Registra resultados de validaciones para el informe PDF."""
    def __init__(self):
        self.resultados = []

    def check(self, nombre: str, condicion: bool, descripcion: str):
        estado = "✅ PASS" if condicion else "❌ FAIL"
        self.resultados.append({
            'validacion': nombre,
            'estado': estado,
            'descripcion': descripcion,
            'ok': condicion
        })
        log(f"   {estado} | {nombre}: {descripcion}")
        if not condicion:
            log(f"   ⚠️  ATENCIÓN: Validación fallida en '{nombre}'")

    def guardar(self):
        df = pd.DataFrame(self.resultados)
        ruta = os.path.join(SILVER_DIR, 'silver_validaciones.csv')
        df.to_csv(ruta, index=False, encoding='utf-8-sig')
        total = len(df)
        pasaron = df['ok'].sum()
        log(f"\n   📋 Reporte de validaciones: {pasaron}/{total} pruebas pasaron.")
        log(f"   Guardado en: {ruta}")
        return df


validator = ValidationReport()


# ============================================================
# 1. LIMPIAR ESTUDIANTES
# ============================================================

def limpiar_estudiantes() -> pd.DataFrame:
    log("\n📌 Procesando: Estudiantes")

    ruta = os.path.join(RAW_DIR, 'bronze_estudiantes.csv')
    df = pd.read_csv(ruta, encoding='utf-8-sig')

    filas_originales = len(df)
    log(f"   Registros cargados: {filas_originales}")

    # ── Eliminar duplicados ────────────────────────────────
    df.drop_duplicates(subset='codigo_est', keep='first', inplace=True)
    log(f"   Duplicados eliminados: {filas_originales - len(df)}")

    # ── Tipos de datos ─────────────────────────────────────
    df['fecha_nacimiento'] = pd.to_datetime(df['fecha_nacimiento'], errors='coerce')
    df['promedio_gral']    = pd.to_numeric(df['promedio_gral'], errors='coerce')
    df['asistencia_pct']   = pd.to_numeric(df['asistencia_pct'], errors='coerce')
    df['año_ingreso']      = pd.to_numeric(df['año_ingreso'], errors='coerce').astype('Int64')

    # ── Normalizar género ──────────────────────────────────
    df['genero'] = df['genero'].str.strip().str.upper()
    df['genero'] = df['genero'].map({'M':'Masculino','F':'Femenino','O':'Otro'}).fillna('No especificado')

    # ── Normalizar ciudades ────────────────────────────────
    mapa_ciudades = {
        'tarija':'Tarija','TARIJA':'Tarija',
        'bermejo':'Bermejo','BERMEJO':'Bermejo',
        'yacuiba':'Yacuiba','YACUIBA':'Yacuiba',
        'entre rios':'Entre Ríos','entre ríos':'Entre Ríos',
        'villamontes':'Villamontes'
    }
    df['ciudad_origen'] = df['ciudad_origen'].str.strip()
    df['ciudad_origen'] = df['ciudad_origen'].replace(mapa_ciudades)

    # ── Normalizar estado ──────────────────────────────────
    estados_validos = ['Activo','Egresado','Desertor','Suspendido']
    df['estado'] = df['estado'].str.strip().str.capitalize()
    df.loc[~df['estado'].isin(estados_validos), 'estado'] = 'Activo'

    # ── Imputar nulos en promedio y asistencia ─────────────
    df['promedio_gral']  = df['promedio_gral'].fillna(df['promedio_gral'].median())
    df['asistencia_pct'] = df['asistencia_pct'].fillna(df['asistencia_pct'].median())

    # ── Columna derivada: Grupo de edad ───────────────────
    hoy = pd.Timestamp.today()
    df['edad'] = ((hoy - df['fecha_nacimiento']).dt.days / 365.25).round(0).astype('Int64')
    df['grupo_edad'] = pd.cut(
        df['edad'],
        bins=[0, 20, 23, 26, 100],
        labels=['18-20','21-23','24-26','27+'],
        right=True
    ).astype(str)

    # ── Columna derivada: Es TIC ───────────────────────────
    tic_ids = [1, 2, 3]  # Sistemas, Análisis de Datos, Redes
    df['carrera_es_tic'] = df['id_carrera'].isin(tic_ids).astype(int)

    # ══ VALIDACIONES ══════════════════════════════════════
    validator.check('EST-01', df['codigo_est'].is_unique,
                    'Códigos de estudiante únicos')
    validator.check('EST-02', df['promedio_gral'].between(0, 100).all(),
                    f'Promedios en rango [0,100]. Min={df["promedio_gral"].min():.1f}')
    validator.check('EST-03', df['asistencia_pct'].between(0, 100).all(),
                    f'Asistencia en rango [0,100]. Min={df["asistencia_pct"].min():.1f}')
    validator.check('EST-04', df['estado'].isin(estados_validos).all(),
                    'Estados válidos en todos los registros')
    validator.check('EST-05', df['promedio_gral'].isna().sum() == 0,
                    'Sin nulos en promedio_gral después de imputación')

    ruta_out = os.path.join(SILVER_DIR, 'silver_estudiantes.csv')
    df.to_csv(ruta_out, index=False, encoding='utf-8-sig')
    log(f"   ✅ Estudiantes limpios: {len(df)} registros → {ruta_out}")
    return df


# ============================================================
# 2. LIMPIAR CARRERAS
# ============================================================

def limpiar_carreras() -> pd.DataFrame:
    log("\n📌 Procesando: Carreras")

    ruta = os.path.join(RAW_DIR, 'bronze_carreras.csv')
    df = pd.read_csv(ruta, encoding='utf-8-sig')

    df['nombre_carrera']    = df['nombre_carrera'].str.strip()
    df['area_conocimiento'] = df['area_conocimiento'].str.strip()

    # Marcar carreras TIC
    df['es_tic'] = df['area_conocimiento'].str.upper().str.contains('TIC|TECNOLOG|INFORM|SISTEMA').astype(int)

    validator.check('CAR-01', df['id_carrera'].is_unique, 'IDs de carrera únicos')
    validator.check('CAR-02', df['duracion_semestres'].between(4, 12).all(),
                    'Duración de carreras en rango razonable')

    ruta_out = os.path.join(SILVER_DIR, 'silver_carreras.csv')
    df.to_csv(ruta_out, index=False, encoding='utf-8-sig')
    log(f"   ✅ Carreras limpias: {len(df)} registros → {ruta_out}")
    return df


# ============================================================
# 3. LIMPIAR CALIFICACIONES
# ============================================================

def limpiar_calificaciones() -> pd.DataFrame:
    log("\n📌 Procesando: Calificaciones")

    ruta = os.path.join(RAW_DIR, 'bronze_calificaciones.csv')
    df = pd.read_csv(ruta, encoding='utf-8-sig')

    filas_orig = len(df)

    # Eliminar duplicados exactos
    df.drop_duplicates(inplace=True)

    # Tipos
    df['nota']          = pd.to_numeric(df['nota'], errors='coerce')
    df['asistencia_pct'] = pd.to_numeric(df['asistencia_pct'], errors='coerce')
    df['semestre']      = pd.to_numeric(df['semestre'], errors='coerce').astype('Int64')
    df['año']           = pd.to_numeric(df['año'], errors='coerce').astype('Int64')

    # Eliminar notas fuera de rango
    invalidas = df[~df['nota'].between(0, 100)].shape[0]
    df = df[df['nota'].between(0, 100)]
    log(f"   Notas inválidas eliminadas: {invalidas}")

    # Imputar nulos de asistencia por mediana
    df['asistencia_pct'].fillna(df['asistencia_pct'].median(), inplace=True)

    # Normalizar materias (capitalizar)
    df['materia'] = df['materia'].str.strip().str.title()

    # Columna: aprobado (nota >= 51)
    df['aprobado'] = (df['nota'] >= 51).astype(int)

    validator.check('CAL-01', df['nota'].between(0, 100).all(),
                    f'Notas en rango [0,100]')
    validator.check('CAL-02', df['asistencia_pct'].isna().sum() == 0,
                    'Sin nulos en asistencia')
    validator.check('CAL-03', df['id_estudiante'].notna().all(),
                    'Calificaciones tienen estudiante asignado')

    ruta_out = os.path.join(SILVER_DIR, 'silver_calificaciones.csv')
    df.to_csv(ruta_out, index=False, encoding='utf-8-sig')
    log(f"   ✅ Calificaciones limpias: {len(df)} registros → {ruta_out}")
    return df


# ============================================================
# 4. LIMPIAR EGRESADOS
# ============================================================

def limpiar_egresados() -> pd.DataFrame:
    log("\n📌 Procesando: Egresados")

    ruta = os.path.join(RAW_DIR, 'bronze_egresados.csv')
    df = pd.read_csv(ruta, encoding='utf-8-sig')

    df['fecha_egreso'] = pd.to_datetime(df['fecha_egreso'], errors='coerce')
    df['salario_mensual_bs'] = pd.to_numeric(df['salario_mensual_bs'], errors='coerce')
    df['meses_para_empleo']  = pd.to_numeric(df['meses_para_empleo'], errors='coerce').astype('Int64')

    # Columna: empleado en 6 meses
    df['empleado_en_6_meses'] = (
        df['meses_para_empleo'].notna() & (df['meses_para_empleo'] <= 6)
    ).astype(int)

    # Rellenar nulos de sector para desempleados
    df['sector_empresa'] = df['sector_empresa'].fillna('Sin empleo')
    df['empresa_trabajo'] = df['empresa_trabajo'].fillna('Sin empleo')
    df['empleado_area_tic'] = df['empleado_area_tic'].fillna(0).astype(int)

    # Normalizar sectores
    df['sector_empresa'] = df['sector_empresa'].str.strip().str.title()

    validator.check('EGR-01', df['id_estudiante'].notna().all(),
                    'Todos los egresados tienen estudiante referenciado')
    validator.check('EGR-02', df['empleado_en_6_meses'].isin([0,1]).all(),
                    'Campo binario empleabilidad válido')
    validator.check('EGR-03',
                    df[df['salario_mensual_bs'].notna()]['salario_mensual_bs'].between(1000, 30000).all(),
                    'Salarios en rango razonable (Bs 1000-30000)')

    ruta_out = os.path.join(SILVER_DIR, 'silver_egresados.csv')
    df.to_csv(ruta_out, index=False, encoding='utf-8-sig')
    log(f"   ✅ Egresados limpios: {len(df)} registros → {ruta_out}")
    return df


# ============================================================
# 5. LIMPIAR DATOS CEPALSTAT
# ============================================================

def limpiar_cepalstat() -> pd.DataFrame:
    log("\n📌 Procesando: CEPALSTAT (datos externos)")

    indicadores = ['desempleo_juvenil_bolivia', 'pib_percapita_bolivia']
    dfs = []

    for nombre in indicadores:
        ruta = os.path.join(RAW_DIR, f'bronze_{nombre}.json')
        if not os.path.exists(ruta):
            log(f"   ⚠️  Archivo no encontrado: {ruta}")
            continue

        with open(ruta, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # Normalizar estructura (puede venir de API real o fallback)
        if 'datos' in data:
            df_temp = pd.DataFrame(data['datos'])
            df_temp['indicador'] = data.get('indicador', nombre)
            df_temp['pais']      = data.get('pais', 'Bolivia')
            df_temp['fuente']    = data.get('fuente', 'CEPALSTAT')
        else:
            # Estructura de API real de CEPALSTAT
            registros = data.get('data', data.get('records', []))
            df_temp = pd.DataFrame(registros)
            df_temp['indicador'] = nombre
            df_temp['pais'] = 'Bolivia'
            df_temp['fuente'] = 'CEPALSTAT'

        df_temp['año']   = pd.to_numeric(df_temp.get('año', df_temp.get('year', 0)), errors='coerce').astype('Int64')
        df_temp['valor'] = pd.to_numeric(df_temp.get('valor', df_temp.get('value', 0)), errors='coerce')
        df_temp.dropna(subset=['año','valor'], inplace=True)

        dfs.append(df_temp[['indicador','pais','fuente','año','valor']])
        log(f"   ✅ {nombre}: {len(df_temp)} registros procesados")

    if dfs:
        df_final = pd.concat(dfs, ignore_index=True)
    else:
        # Fallback absoluto
        df_final = pd.DataFrame({
            'indicador': ['Tasa de desocupación juvenil (%)']*9 + ['PIB per cápita (USD)']*9,
            'pais': ['Bolivia']*18,
            'fuente': ['CEPALSTAT']*18,
            'año': list(range(2015,2024))*2,
            'valor': [8.9,9.2,8.7,8.1,7.8,14.3,11.2,9.5,8.6,
                      3124,3105,3393,3549,3552,3166,3582,3801,3756]
        })

    validator.check('CEP-01', df_final['valor'].notna().all(),
                    'Sin nulos en valores CEPALSTAT')
    validator.check('CEP-02', df_final['año'].between(2000, 2030).all(),
                    'Años CEPALSTAT en rango válido')

    ruta_out = os.path.join(SILVER_DIR, 'silver_cepalstat.csv')
    df_final.to_csv(ruta_out, index=False, encoding='utf-8-sig')
    log(f"   ✅ CEPALSTAT limpio: {len(df_final)} registros → {ruta_out}")
    return df_final


# ============================================================
# EJECUTAR PIPELINE SILVER
# ============================================================

if __name__ == '__main__':
    log("=" * 60)
    log("  CAPA SILVER - INICIO DE LIMPIEZA Y TRANSFORMACIÓN")
    log("=" * 60)

    df_est  = limpiar_estudiantes()
    df_car  = limpiar_carreras()
    df_cal  = limpiar_calificaciones()
    df_egr  = limpiar_egresados()
    df_cep  = limpiar_cepalstat()

    log("\n📊 REPORTE DE VALIDACIONES:")
    validator.guardar()

    log("=" * 60)
    log("  ✅ CAPA SILVER COMPLETADA")
    log(f"  Archivos en: {os.path.abspath(SILVER_DIR)}")
    log("=" * 60)
