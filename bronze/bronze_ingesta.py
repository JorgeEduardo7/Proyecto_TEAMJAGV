"""
============================================================
CAPA BRONZE - Ingesta de Datos
BI Educación Bolivia | Instituto Técnico Superior
============================================================
Extrae datos crudos de:
  1. SQL Server (fuente interna)
  2. CEPALSTAT API (fuente externa)
  3. CSV simulado de admisiones y egresados

Guarda todo como archivos crudos sin transformación.
============================================================
"""

import os
import json
import requests
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv

# Si no hay .env, usar valores por defecto para demo
load_dotenv()

# ── Rutas de salida ──────────────────────────────────────────
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '..', 'data', 'raw')
os.makedirs(OUTPUT_DIR, exist_ok=True)

LOG_FILE = os.path.join(OUTPUT_DIR, 'bronze_log.txt')

def log(msg: str):
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    line = f"[{timestamp}] {msg}"
    print(line)
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(line + '\n')


# ============================================================
# 1. EXTRACCIÓN DESDE SQL SERVER
# ============================================================

def extraer_datos_sql():
    """
    Conecta a SQL Server y extrae todas las tablas operacionales.
    Si no hay conexión disponible, genera datos sintéticos realistas.
    """
    log("📂 Iniciando extracción desde SQL Server...")

    server   = os.getenv('DB_SERVER', 'localhost')
    database = os.getenv('DB_NAME', 'InstitucionEducativa')
    user     = os.getenv('DB_USER', 'sa')
    password = os.getenv('DB_PASSWORD', 'TuPassword')

    try:
        from sqlalchemy import create_engine, text
        conn_str = (
            f"mssql+pyodbc://{user}:{password}@{server}/{database}"
            "?driver=ODBC+Driver+17+for+SQL+Server&TrustServerCertificate=yes"
        )
        engine = create_engine(conn_str, connect_args={"timeout": 10})

        tablas = {
            'estudiantes':    'SELECT * FROM dbo.Estudiantes',
            'carreras':       'SELECT * FROM dbo.Carreras',
            'calificaciones': 'SELECT * FROM dbo.Calificaciones',
            'egresados':      'SELECT * FROM dbo.Egresados',
        }

        for nombre, query in tablas.items():
            df = pd.read_sql(text(query), engine)
            ruta = os.path.join(OUTPUT_DIR, f'bronze_{nombre}.csv')
            df.to_csv(ruta, index=False, encoding='utf-8-sig')
            log(f"   ✅ {nombre}: {len(df)} registros → {ruta}")

        log("✅ Extracción SQL completada.\n")

    except Exception as e:
        log(f"   ⚠️  Sin conexión SQL Server ({e}). Generando datos sintéticos...")
        _generar_datos_sinteticos()


def _generar_datos_sinteticos():
    """Genera CSVs de datos simulados cuando no hay SQL Server disponible."""
    import random

    random.seed(42)

    carreras_data = {
        'id_carrera': [1,2,3,4,5,6],
        'nombre_carrera': [
            'Ingeniería de Sistemas','Análisis de Datos',
            'Redes y Telecomunicaciones','Administración de Empresas',
            'Contaduría Pública','Diseño Gráfico Digital'
        ],
        'area_conocimiento': [
            'TIC','TIC','TIC','Administración','Finanzas','Arte y Diseño'
        ],
        'duracion_semestres': [10,8,8,8,8,6],
        'activa': [1,1,1,1,1,1]
    }
    pd.DataFrame(carreras_data).to_csv(
        os.path.join(OUTPUT_DIR, 'bronze_carreras.csv'), index=False, encoding='utf-8-sig')

    nombres = ['Carlos','Lucía','Juan','María','Pedro','Ana','Roberto','Sofía',
               'Diego','Valentina','Marcos','Camila','Andrés','Isabella','Sebastián',
               'Daniela','Gabriel','Natalia','Kevin','Fernanda','Luis','Alejandra',
               'Mateo','Valeria','Miguel','Patricia','Fernando','Rosa']
    apellidos = ['Mamani','Flores','Quispe','Condori','Vargas','Salinas','Choque',
                 'Torrez','Aguilar','Rojas','Zenteno','Paz','Cruz','Lima','Morales',
                 'Soto','Arce','Gutierrez','Vaca','Cáceres','Ibáñez','Salces',
                 'Orellana','Mendoza','García','López']
    ciudades = ['Tarija','Bermejo','Yacuiba','Entre Ríos','Villamontes','Tarija','Tarija']
    estados  = ['Activo']*14 + ['Egresado']*6 + ['Desertor']*4

    rows = []
    for i in range(24):
        año = 2020 + (i // 6)
        estado = estados[i % len(estados)]
        prom = round(random.uniform(28 if estado=='Desertor' else 60,
                                    55 if estado=='Desertor' else 95), 2)
        asist = round(random.uniform(30 if estado=='Desertor' else 65,
                                     60 if estado=='Desertor' else 98), 2)
        rows.append({
            'id_estudiante': i+1,
            'codigo_est': f'{año}-{str(i%6+1).zfill(3)}',
            'nombre': nombres[i % len(nombres)],
            'apellido': apellidos[i % len(apellidos)],
            'fecha_nacimiento': f'{2000 + random.randint(0,4)}-{random.randint(1,12):02d}-{random.randint(1,28):02d}',
            'ciudad_origen': random.choice(ciudades),
            'genero': random.choice(['M','F']),
            'id_carrera': random.randint(1,6),
            'semestre_ingreso': 1,
            'año_ingreso': año,
            'estado': estado,
            'promedio_gral': prom,
            'asistencia_pct': asist
        })
    pd.DataFrame(rows).to_csv(
        os.path.join(OUTPUT_DIR, 'bronze_estudiantes.csv'), index=False, encoding='utf-8-sig')

    # Calificaciones
    materias = ['Programación I','Base de Datos I','Redes I','Análisis Estadístico',
                'Python para Datos','Machine Learning I','Gestión Empresarial',
                'Programación Web','Inglés Técnico','Emprendimiento']
    cal_rows = []
    for est in rows:
        if est['estado'] != 'Desertor':
            for sem in range(1, 5):
                for mat in random.sample(materias, 3):
                    cal_rows.append({
                        'id_estudiante': est['id_estudiante'],
                        'materia': mat,
                        'semestre': sem,
                        'año': est['año_ingreso'] + (sem-1)//2,
                        'nota': round(random.uniform(50, 95), 2),
                        'asistencia_pct': round(random.uniform(65, 98), 2)
                    })
    pd.DataFrame(cal_rows).to_csv(
        os.path.join(OUTPUT_DIR, 'bronze_calificaciones.csv'), index=False, encoding='utf-8-sig')

    # Egresados
    empresas = [
        ('Entel Bolivia','Telecomunicaciones',1),
        ('Banco FIE','Finanzas',0),
        ('YPFB','Energía',0),
        ('NTT Data Bolivia','TIC',1),
        ('INE Bolivia','Gobierno',1),
        ('Softland','Software',1),
        (None, None, None),
    ]
    egr_rows = []
    for est in rows:
        if est['estado'] == 'Egresado':
            emp = random.choice(empresas)
            egr_rows.append({
                'id_egresado': len(egr_rows)+1,
                'id_estudiante': est['id_estudiante'],
                'fecha_egreso': f'202{random.randint(3,4)}-{random.randint(6,12):02d}-15',
                'empresa_trabajo': emp[0],
                'sector_empresa': emp[1],
                'cargo': random.choice(['Analista de Datos','Técnico de Sistemas','Desarrollador','Consultor BI','Sin empleo']),
                'salario_mensual_bs': round(random.uniform(4500,9000),2) if emp[0] else None,
                'meses_para_empleo': random.randint(1,8) if emp[0] else None,
                'empleado_area_tic': emp[2],
                'ciudad_trabajo': random.choice(['Tarija','La Paz','Santa Cruz'])
            })
    pd.DataFrame(egr_rows).to_csv(
        os.path.join(OUTPUT_DIR, 'bronze_egresados.csv'), index=False, encoding='utf-8-sig')

    log("   ✅ Datos sintéticos generados correctamente.")


# ============================================================
# 2. EXTRACCIÓN DESDE CEPALSTAT
# ============================================================

def extraer_cepalstat():
    """
    Extrae indicadores macroeconómicos de CEPALSTAT relevantes:
    - Desempleo juvenil en Bolivia
    - PIB per cápita Bolivia
    """
    log("🌐 Iniciando extracción desde CEPALSTAT...")

    # CEPALSTAT - indicadores reales disponibles vía API JSON
    # Indicador 2030 = Tasa de desocupación juvenil
    indicadores = {
        'desempleo_juvenil_bolivia': {
            'url': 'https://api.cepal.org/api/v1/indicator/2030/data?country=BOL&format=json',
            'descripcion': 'Tasa de desocupación juvenil - Bolivia'
        },
        'pib_percapita_bolivia': {
            'url': 'https://api.cepal.org/api/v1/indicator/1/data?country=BOL&format=json',
            'descripcion': 'PIB per cápita - Bolivia'
        }
    }

    for nombre, config in indicadores.items():
        try:
            resp = requests.get(config['url'], timeout=15)
            resp.raise_for_status()
            data = resp.json()

            # Guardar JSON crudo
            ruta_json = os.path.join(OUTPUT_DIR, f'bronze_{nombre}.json')
            with open(ruta_json, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            log(f"   ✅ CEPALSTAT {nombre} → {ruta_json}")

        except Exception as e:
            log(f"   ⚠️  Error CEPALSTAT ({nombre}): {e}. Usando datos históricos embebidos.")
            _guardar_cepalstat_fallback(nombre)


def _guardar_cepalstat_fallback(nombre: str):
    """Datos históricos reales de CEPALSTAT embebidos como fallback."""
    fallback = {
        'desempleo_juvenil_bolivia': {
            'indicador': 'Tasa de desocupación juvenil (%)',
            'pais': 'Bolivia',
            'fuente': 'CEPALSTAT',
            'datos': [
                {'año': 2015, 'valor': 8.9},
                {'año': 2016, 'valor': 9.2},
                {'año': 2017, 'valor': 8.7},
                {'año': 2018, 'valor': 8.1},
                {'año': 2019, 'valor': 7.8},
                {'año': 2020, 'valor': 14.3},  # COVID
                {'año': 2021, 'valor': 11.2},
                {'año': 2022, 'valor': 9.5},
                {'año': 2023, 'valor': 8.6},
            ]
        },
        'pib_percapita_bolivia': {
            'indicador': 'PIB per cápita (USD corrientes)',
            'pais': 'Bolivia',
            'fuente': 'CEPALSTAT',
            'datos': [
                {'año': 2015, 'valor': 3124},
                {'año': 2016, 'valor': 3105},
                {'año': 2017, 'valor': 3393},
                {'año': 2018, 'valor': 3549},
                {'año': 2019, 'valor': 3552},
                {'año': 2020, 'valor': 3166},
                {'año': 2021, 'valor': 3582},
                {'año': 2022, 'valor': 3801},
                {'año': 2023, 'valor': 3756},
            ]
        }
    }

    if nombre in fallback:
        ruta = os.path.join(OUTPUT_DIR, f'bronze_{nombre}.json')
        with open(ruta, 'w', encoding='utf-8') as f:
            json.dump(fallback[nombre], f, ensure_ascii=False, indent=2)
        log(f"   ✅ Fallback CEPALSTAT guardado: {ruta}")


# ============================================================
# 3. EJECUTAR PIPELINE BRONZE
# ============================================================

if __name__ == '__main__':
    log("=" * 60)
    log("  CAPA BRONZE - INICIO DE INGESTA")
    log("=" * 60)

    extraer_datos_sql()
    extraer_cepalstat()

    log("=" * 60)
    log("  ✅ CAPA BRONZE COMPLETADA")
    log(f"  Archivos en: {os.path.abspath(OUTPUT_DIR)}")
    log("=" * 60)
