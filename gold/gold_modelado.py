"""
============================================================
CAPA GOLD - Modelado Estrella y Cálculo de KPIs/OKRs
BI Educación Bolivia | Instituto Técnico Superior
============================================================
Proceso:
  1. Carga datos Silver limpios
  2. Construye dimensiones (Estudiante, Carrera, Tiempo, Empresa)
  3. Construye tablas de hechos (Empleabilidad, Deserción)
  4. Calcula KPIs estratégicos y OKR
  5. Exporta tablas Gold listas para el dashboard

KPIs:
  - KPI1: Tasa de Empleabilidad a 6 meses
  - KPI2: Tasa de Deserción Semestral
  - KPI3: % Egresados en Áreas TIC

OKR: Consolidar cultura basada en datos
============================================================
"""

import os
import pandas as pd
import numpy as np
from datetime import datetime

BASE_DIR   = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SILVER_DIR = os.path.join(BASE_DIR, 'data', 'silver')
GOLD_DIR   = os.path.join(BASE_DIR, 'data', 'gold')
os.makedirs(GOLD_DIR, exist_ok=True)

LOG_FILE = os.path.join(GOLD_DIR, 'gold_log.txt')

def log(msg: str):
    ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    line = f"[{ts}] {msg}"
    print(line)
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(line + '\n')


# ============================================================
# CARGAR DATOS SILVER
# ============================================================

def cargar_silver():
    log("📂 Cargando datos Silver...")
    dfs = {}
    archivos = {
        'estudiantes':    'silver_estudiantes.csv',
        'carreras':       'silver_carreras.csv',
        'calificaciones': 'silver_calificaciones.csv',
        'egresados':      'silver_egresados.csv',
        'cepalstat':      'silver_cepalstat.csv',
    }
    for nombre, archivo in archivos.items():
        ruta = os.path.join(SILVER_DIR, archivo)
        if os.path.exists(ruta):
            dfs[nombre] = pd.read_csv(ruta, encoding='utf-8-sig')
            log(f"   ✅ {nombre}: {len(dfs[nombre])} registros")
        else:
            log(f"   ⚠️  Archivo no encontrado: {ruta} — ejecuta primero silver_transformacion.py")
    return dfs


# ============================================================
# CONSTRUIR DIMENSIONES
# ============================================================

def construir_dim_tiempo() -> pd.DataFrame:
    log("\n⭐ Construyendo: DimTiempo")
    registros = []
    for año in range(2015, 2026):
        for sem in [1, 2]:
            registros.append({
                'id_tiempo':   int(f"{año}{sem}"),
                'año':         año,
                'semestre':    sem,
                'trimestre':   1 if sem == 1 else 3,
                'descripcion': f"{sem}er Semestre {año}" if sem == 1 else f"2do Semestre {año}",
                'periodo_str': f"{año}-S{sem}"
            })
    df = pd.DataFrame(registros)
    ruta = os.path.join(GOLD_DIR, 'gold_dim_tiempo.csv')
    df.to_csv(ruta, index=False, encoding='utf-8-sig')
    log(f"   ✅ DimTiempo: {len(df)} registros → {ruta}")
    return df


def construir_dim_estudiante(df_est: pd.DataFrame) -> pd.DataFrame:
    log("\n⭐ Construyendo: DimEstudiante")
    df = df_est.copy()
    df['nombre_completo'] = df['nombre'] + ' ' + df['apellido']
    dim = df[['id_estudiante','codigo_est','nombre_completo',
              'genero','ciudad_origen','grupo_edad','carrera_es_tic',
              'año_ingreso','estado']].copy()
    dim = dim.rename(columns={'id_estudiante': 'id_dim_estudiante'})
    ruta = os.path.join(GOLD_DIR, 'gold_dim_estudiante.csv')
    dim.to_csv(ruta, index=False, encoding='utf-8-sig')
    log(f"   ✅ DimEstudiante: {len(dim)} registros → {ruta}")
    return dim


def construir_dim_carrera(df_car: pd.DataFrame) -> pd.DataFrame:
    log("\n⭐ Construyendo: DimCarrera")
    dim = df_car[['id_carrera','nombre_carrera','area_conocimiento','es_tic','duracion_semestres']].copy()
    dim = dim.rename(columns={'id_carrera': 'id_dim_carrera'})
    ruta = os.path.join(GOLD_DIR, 'gold_dim_carrera.csv')
    dim.to_csv(ruta, index=False, encoding='utf-8-sig')
    log(f"   ✅ DimCarrera: {len(dim)} registros → {ruta}")
    return dim


def construir_dim_empresa(df_egr: pd.DataFrame) -> pd.DataFrame:
    log("\n⭐ Construyendo: DimEmpresa")
    empresas = df_egr[['empresa_trabajo','sector_empresa','ciudad_trabajo','empleado_area_tic']].copy()
    empresas = empresas.drop_duplicates(subset='empresa_trabajo')
    empresas = empresas.reset_index(drop=True)
    empresas['id_dim_empresa'] = empresas.index + 1
    empresas = empresas.rename(columns={
        'empresa_trabajo': 'nombre_empresa',
        'sector_empresa':  'sector',
        'ciudad_trabajo':  'ciudad',
        'empleado_area_tic': 'es_sector_tic'
    })
    ruta = os.path.join(GOLD_DIR, 'gold_dim_empresa.csv')
    empresas.to_csv(ruta, index=False, encoding='utf-8-sig')
    log(f"   ✅ DimEmpresa: {len(empresas)} registros → {ruta}")
    return empresas


# ============================================================
# CONSTRUIR TABLAS DE HECHOS
# ============================================================

def construir_hecho_empleabilidad(dfs: dict, dim_empresa: pd.DataFrame) -> pd.DataFrame:
    log("\n📊 Construyendo: HechoEmpleabilidad")

    df_est = dfs['estudiantes']
    df_egr = dfs['egresados']

    # Unir egresados con estudiantes
    df = df_egr.merge(df_est[['id_estudiante','id_carrera','promedio_gral','asistencia_pct']], 
                       on='id_estudiante', how='left')

    # Obtener año de egreso para asignar id_tiempo
    df['fecha_egreso'] = pd.to_datetime(df['fecha_egreso'], errors='coerce')
    df['año_egreso']   = df['fecha_egreso'].dt.year
    df['sem_egreso']   = df['fecha_egreso'].dt.month.apply(lambda m: 1 if m <= 6 else 2)
    df['id_tiempo']    = (df['año_egreso'].astype(str) + df['sem_egreso'].astype(str)).astype(int)

    # Mapear empresa
    dim_emp_map = dim_empresa.set_index('nombre_empresa')['id_dim_empresa'].to_dict()
    df['id_dim_empresa'] = df['empresa_trabajo'].map(dim_emp_map).fillna(-1).astype(int)

    hecho = df[[
        'id_tiempo', 'id_estudiante', 'id_carrera', 'id_dim_empresa',
        'empleado_en_6_meses', 'empleado_area_tic',
        'meses_para_empleo', 'salario_mensual_bs',
        'promedio_gral', 'asistencia_pct'
    ]].copy()

    hecho.rename(columns={
        'id_estudiante': 'id_dim_estudiante',
        'id_carrera':    'id_dim_carrera',
        'empleado_en_6_meses': 'empleado'
    }, inplace=True)

    hecho['id_hecho'] = range(1, len(hecho)+1)

    ruta = os.path.join(GOLD_DIR, 'gold_hecho_empleabilidad.csv')
    hecho.to_csv(ruta, index=False, encoding='utf-8-sig')
    log(f"   ✅ HechoEmpleabilidad: {len(hecho)} registros → {ruta}")
    return hecho


def construir_hecho_desercion(dfs: dict) -> pd.DataFrame:
    log("\n📊 Construyendo: HechoDesercion")

    df_est = dfs['estudiantes']
    df_cal = dfs['calificaciones']

    desertores = df_est[df_est['estado'] == 'Desertor'].copy()

    # Para cada desertor, obtener su último semestre con calificaciones
    ultimo_sem = df_cal.groupby('id_estudiante').agg(
        semestre_max=('semestre', 'max'),
        nota_promedio=('nota', 'mean'),
        asistencia_prom=('asistencia_pct', 'mean'),
        año_max=('año', 'max')
    ).reset_index()

    hecho = desertores.merge(ultimo_sem, on='id_estudiante', how='left')
    hecho['año_desercion'] = hecho['año_max'].fillna(hecho['año_ingreso']).astype(int)
    hecho['id_tiempo'] = (hecho['año_desercion'].astype(str) + '1').astype(int)

    hecho_final = hecho[[
        'id_tiempo','id_estudiante','id_carrera',
        'semestre_max','nota_promedio','asistencia_prom'
    ]].copy()

    hecho_final.rename(columns={
        'id_estudiante': 'id_dim_estudiante',
        'id_carrera':    'id_dim_carrera',
        'semestre_max':  'semestre_desercion',
        'nota_promedio': 'promedio_al_desertar',
        'asistencia_prom': 'asistencia_al_desertar'
    }, inplace=True)

    hecho_final['deserto'] = 1
    hecho_final['id_hecho'] = range(1, len(hecho_final)+1)

    ruta = os.path.join(GOLD_DIR, 'gold_hecho_desercion.csv')
    hecho_final.to_csv(ruta, index=False, encoding='utf-8-sig')
    log(f"   ✅ HechoDesercion: {len(hecho_final)} registros → {ruta}")
    return hecho_final


# ============================================================
# CALCULAR KPIs Y OKR
# ============================================================

def calcular_kpis(dfs: dict, hecho_emp: pd.DataFrame, hecho_des: pd.DataFrame) -> pd.DataFrame:
    log("\n Calculando KPIs y OKR...")

    df_est = dfs['estudiantes']
    df_car = dfs['carreras']
    df_egr = dfs['egresados']
    df_cep = dfs['cepalstat']

    resultados = []

    # ── KPI 1: Tasa de Empleabilidad a 6 meses ──────────────
    total_egresados = len(df_egr)
    empleados_6m    = df_egr['empleado_en_6_meses'].sum() if 'empleado_en_6_meses' in df_egr.columns else 0
    kpi1 = round((empleados_6m / total_egresados * 100), 2) if total_egresados > 0 else 0.0

    resultados.append({
        'kpi_id': 'KPI-01',
        'nombre': 'Tasa de Empleabilidad (6 meses)',
        'descripcion': 'Porcentaje de egresados que consiguen empleo en el área de estudio en ≤6 meses',
        'valor': kpi1,
        'unidad': '%',
        'meta': 70.0,
        'estado': '✅ En meta' if kpi1 >= 70 else '⚠️ Por debajo de meta',
        'ods': 'ODS 8',
        'formula': f'({empleados_6m} empleados / {total_egresados} egresados) × 100',
        'fecha_calculo': datetime.now().strftime('%Y-%m-%d')
    })

    # ── KPI 2: Tasa de Deserción ─────────────────────────────
    total_est     = len(df_est)
    desertores    = len(df_est[df_est['estado'] == 'Desertor'])
    kpi2 = round((desertores / total_est * 100), 2) if total_est > 0 else 0.0

    resultados.append({
        'kpi_id': 'KPI-02',
        'nombre': 'Tasa de Deserción Semestral',
        'descripcion': 'Porcentaje de estudiantes que abandonan sus estudios',
        'valor': kpi2,
        'unidad': '%',
        'meta': 15.0,
        'estado': '✅ En meta' if kpi2 <= 15 else '⚠️ Por encima del límite',
        'ods': 'ODS 4 / ODS 8',
        'formula': f'({desertores} desertores / {total_est} total) × 100',
        'fecha_calculo': datetime.now().strftime('%Y-%m-%d')
    })

    # ── KPI 3: % Egresados en Áreas TIC ──────────────────────
    egresados_empleados = df_egr[df_egr['empresa_trabajo'] != 'Sin empleo']
    total_empleados = len(egresados_empleados)
    en_tic = df_egr['empleado_area_tic'].sum() if 'empleado_area_tic' in df_egr.columns else 0
    kpi3 = round((en_tic / total_empleados * 100), 2) if total_empleados > 0 else 0.0

    resultados.append({
        'kpi_id': 'KPI-03',
        'nombre': 'Egresados en Áreas TIC',
        'descripcion': 'De los egresados empleados, % que trabaja en tecnología/TIC',
        'valor': kpi3,
        'unidad': '%',
        'meta': 50.0,
        'estado': '✅ En meta' if kpi3 >= 50 else '⚠️ Por debajo de meta',
        'ods': 'ODS 8 / ODS 9',
        'formula': f'({int(en_tic)} en TIC / {total_empleados} empleados) × 100',
        'fecha_calculo': datetime.now().strftime('%Y-%m-%d')
    })

    # ── OKR: Progreso hacia cultura de datos ─────────────────
    # Resultado Clave 2: Incrementar empleabilidad en 15%
    okr_baseline = 55.0  # línea base asumida del año anterior
    okr_progreso = round(((kpi1 - okr_baseline) / 15 * 100), 1) if kpi1 > okr_baseline else 0.0

    resultados.append({
        'kpi_id': 'OKR-01',
        'nombre': 'OKR: Incremento Empleabilidad +15%',
        'descripcion': 'Objetivo: incrementar tasa de empleabilidad en 15% al cierre del período académico',
        'valor': okr_progreso,
        'unidad': '% de avance',
        'meta': 100.0,
        'estado': '✅ Logrado' if okr_progreso >= 100 else f'🔄 En progreso ({okr_progreso}%)',
        'ods': 'ODS 8',
        'formula': f'(({kpi1}% actual - {okr_baseline}% baseline) / 15pp meta) × 100',
        'fecha_calculo': datetime.now().strftime('%Y-%m-%d')
    })

    df_kpi = pd.DataFrame(resultados)

    log(f"\n   📊 KPI 1 - Empleabilidad a 6 meses:  {kpi1}%  (meta: 70%)")
    log(f"   📊 KPI 2 - Tasa de Deserción:         {kpi2}%  (meta: ≤15%)")
    log(f"   📊 KPI 3 - Egresados en TIC:          {kpi3}%  (meta: 50%)")
    log(f"   📊 OKR   - Progreso empleabilidad:    {okr_progreso}%")

    ruta = os.path.join(GOLD_DIR, 'gold_kpis.csv')
    df_kpi.to_csv(ruta, index=False, encoding='utf-8-sig')
    log(f"\n   ✅ KPIs guardados → {ruta}")
    return df_kpi


def calcular_analisis_por_carrera(dfs: dict) -> pd.DataFrame:
    log("\n Calculando análisis por carrera...")

    df_est = dfs['estudiantes']
    df_car = dfs['carreras']
    df_egr = dfs['egresados']

    df = df_est.merge(df_car[['id_carrera','nombre_carrera','area_conocimiento','es_tic']],
                      on='id_carrera', how='left')

    resumen = df.groupby(['nombre_carrera','area_conocimiento','es_tic']).agg(
        total_estudiantes=('id_estudiante','count'),
        activos=('estado', lambda x: (x=='Activo').sum()),
        egresados=('estado', lambda x: (x=='Egresado').sum()),
        desertores=('estado', lambda x: (x=='Desertor').sum()),
        promedio_gral=('promedio_gral','mean'),
        asistencia_pct=('asistencia_pct','mean')
    ).reset_index()

    resumen['tasa_desercion_pct']  = round(resumen['desertores'] / resumen['total_estudiantes'] * 100, 2)
    resumen['tasa_egreso_pct']     = round(resumen['egresados'] / resumen['total_estudiantes'] * 100, 2)
    resumen['promedio_gral']       = resumen['promedio_gral'].round(2)
    resumen['asistencia_pct']      = resumen['asistencia_pct'].round(2)

    ruta = os.path.join(GOLD_DIR, 'gold_analisis_carrera.csv')
    resumen.to_csv(ruta, index=False, encoding='utf-8-sig')
    log(f"   ✅ Análisis por carrera: {len(resumen)} carreras → {ruta}")
    return resumen


def calcular_tendencia_empleabilidad(dfs: dict) -> pd.DataFrame:
    log("\n Calculando tendencia de empleabilidad + CEPALSTAT...")

    df_egr = dfs['egresados']
    df_cep = dfs['cepalstat']

    df_egr['fecha_egreso'] = pd.to_datetime(df_egr['fecha_egreso'], errors='coerce')
    df_egr['año_egreso']   = df_egr['fecha_egreso'].dt.year

    tendencia = df_egr.groupby('año_egreso').agg(
        total_egresados=('id_egresado','count'),
        empleados_6m=('empleado_en_6_meses','sum'),
        en_tic=('empleado_area_tic','sum'),
        salario_promedio=('salario_mensual_bs','mean')
    ).reset_index()
    tendencia['tasa_empleabilidad_pct'] = round(tendencia['empleados_6m'] / tendencia['total_egresados'] * 100, 2)
    tendencia['tasa_tic_pct']           = round(tendencia['en_tic'] / tendencia['total_egresados'] * 100, 2)
    tendencia['salario_promedio']       = tendencia['salario_promedio'].round(2)

    # Cruzar con desempleo juvenil de CEPALSTAT
    desempleo = df_cep[df_cep['indicador'].str.contains('desocupaci', case=False, na=False)][['año','valor']]
    desempleo = desempleo.rename(columns={'año':'año_egreso','valor':'desempleo_juvenil_pct'})

    tendencia = tendencia.merge(desempleo, on='año_egreso', how='left')

    ruta = os.path.join(GOLD_DIR, 'gold_tendencia_empleabilidad.csv')
    tendencia.to_csv(ruta, index=False, encoding='utf-8-sig')
    log(f"   ✅ Tendencia empleabilidad: {len(tendencia)} períodos → {ruta}")
    return tendencia


# ============================================================
# EJECUTAR PIPELINE GOLD
# ============================================================

if __name__ == '__main__':
    log("=" * 60)
    log("  CAPA GOLD - MODELADO ESTRELLA Y KPIs")
    log("=" * 60)

    dfs = cargar_silver()

    if not dfs:
        log("❌ No se encontraron datos Silver. Ejecuta silver_transformacion.py primero.")
        exit(1)

    # Dimensiones
    dim_tiempo    = construir_dim_tiempo()
    dim_estudiante = construir_dim_estudiante(dfs['estudiantes'])
    dim_carrera   = construir_dim_carrera(dfs['carreras'])
    dim_empresa   = construir_dim_empresa(dfs['egresados'])

    # Hechos
    hecho_emp = construir_hecho_empleabilidad(dfs, dim_empresa)
    hecho_des = construir_hecho_desercion(dfs)

    # KPIs y análisis
    kpis         = calcular_kpis(dfs, hecho_emp, hecho_des)
    por_carrera  = calcular_analisis_por_carrera(dfs)
    tendencia    = calcular_tendencia_empleabilidad(dfs)

    log("=" * 60)
    log("  ✅ CAPA GOLD COMPLETADA")
    log(f"  Archivos en: {os.path.abspath(GOLD_DIR)}")
    log("=" * 60)
