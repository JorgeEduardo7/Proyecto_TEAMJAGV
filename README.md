#  BI Educación Bolivia — Demo Day
**Inteligencia de Negocios (INV-0170) | Universidad Privada Domingo Savio**

> Sistema de Inteligencia de Negocios para mejorar la empleabilidad de egresados y reducir la deserción estudiantil en instituciones de educación técnica superior en Bolivia.

---

## 🗂️ Estructura del Proyecto (Arquitectura Medallón)

```
bi_educacion_bolivia/
│
├── 📁 bronze/                  ← CAPA BRONZE: Ingesta de datos crudos
│   └── bronze_ingesta.py       # Extrae de SQL Server + CEPALSTAT API
│
├── 📁 silver/                  ← CAPA SILVER: Limpieza y transformación
│   └── silver_transformacion.py # Pandas: nulos, duplicados, normalización
│
├── 📁 gold/                    ← CAPA GOLD: Esquema estrella + KPIs
│   └── gold_modelado.py        # Dimensiones, hechos, KPI1/2/3, OKR
│
├── 📁 dashboard/               ← VISUALIZACIÓN: Dashboard interactivo
│   └── app.py                  # Streamlit con storytelling y filtros
│
├── 📁 sql/                     ← BASE DE DATOS
│   └── 01_crear_base_datos.sql # Script SQL Server completo
│
├── 📁 data/                    ← Datos generados automáticamente
│   ├── raw/                    # Archivos Bronze (CSV, JSON)
│   ├── silver/                 # Datos limpios
│   └── gold/                   # Tablas del Data Warehouse
│
├── run_pipeline.py             ← ▶ EJECUTAR TODO AQUÍ
├── requirements.txt
└── .env.example                # Plantilla de configuración
```

---

## ⚙️ INSTALACIÓN PASO A PASO

### Paso 1 — Clonar el repositorio
```bash
git clone https://github.com/TU_USUARIO/bi-educacion-bolivia.git
cd bi-educacion-bolivia
```

### Paso 2 — Crear entorno virtual
```bash
python -m venv venv

# Windows:
venv\Scripts\activate

# Mac/Linux:
source venv/bin/activate
```

### Paso 3 — Instalar dependencias
```bash
pip install -r requirements.txt
```

### Paso 4 — Configurar base de datos (SQL Server)
1. Abrir **SQL Server Management Studio** o **Azure Data Studio**
2. Ejecutar el script: `sql/01_crear_base_datos.sql`
3. El script crea la base de datos `InstitucionEducativa` con datos de muestra

### Paso 5 — Configurar variables de entorno
```bash
cp .env.example .env
# Editar .env con tus credenciales de SQL Server
```

---

## ▶️ EJECUCIÓN

### Opción A — Todo en un comando (recomendado)
```bash
python run_pipeline.py --dash
```

### Opción B — Paso a paso
```bash
# 1. Capa Bronze: Extrae datos
python bronze/bronze_ingesta.py

# 2. Capa Silver: Limpia y transforma
python silver/silver_transformacion.py

# 3. Capa Gold: Modela y calcula KPIs
python gold/gold_modelado.py

# 4. Dashboard: Abre en el navegador
streamlit run dashboard/app.py
```

El dashboard se abre en: **http://localhost:8501**

---

## 📊 KPIs del Proyecto

| ID     | Indicador                        | Fórmula                                      | Meta   | ODS   |
|--------|----------------------------------|----------------------------------------------|--------|-------|
| KPI-01 | Tasa de Empleabilidad (6 meses)  | (Egresados empleados ≤6m / Total egresados) × 100 | ≥70%   | ODS 8 |
| KPI-02 | Tasa de Deserción Semestral      | (Desertores / Total estudiantes) × 100       | ≤15%   | ODS 4 |
| KPI-03 | Egresados en Áreas TIC           | (Empleados en TIC / Total empleados) × 100   | ≥50%   | ODS 8 |
| OKR-01 | Incremento Empleabilidad +15%    | (Actual - Baseline) / 15pp × 100             | 100%   | ODS 8 |

---

## ⭐ Esquema Estrella (Capa Gold)

```
                    ┌──────────────┐
                    │  DimTiempo   │
                    │  id_tiempo   │
                    │  año         │
                    │  semestre    │
                    └──────┬───────┘
                           │
┌────────────────┐    ┌────┴──────────────────┐    ┌──────────────┐
│  DimEstudiante │────│  HechoEmpleabilidad   │────│  DimEmpresa  │
│  id_dim_est    │    │  id_hecho             │    │  id_dim_emp  │
│  nombre        │    │  empleado             │    │  nombre      │
│  genero        │    │  salario_mensual_bs   │    │  sector      │
│  ciudad_origen │    │  meses_para_empleo    │    │  es_tic      │
└────────────────┘    │  empleado_area_tic    │    └──────────────┘
                      └────────┬──────────────┘
                               │
                    ┌──────────┴───────┐
                    │   DimCarrera     │
                    │   id_dim_carrera │
                    │   nombre_carrera │
                    │   area_conoc.    │
                    │   es_tic         │
                    └──────────────────┘
```

---

## 🌐 Fuentes de Datos

| Fuente | Tipo | Descripción |
|--------|------|-------------|
| SQL Server — Sistema Académico | Base de datos interna | Estudiantes, calificaciones, carreras |
| CSV — Admisiones / Egresados | Archivo interno | Encuestas, seguimiento laboral |
| CEPALSTAT API | Externa — JSON/API | Desempleo juvenil Bolivia, PIB per cápita |

**URL CEPALSTAT:**
```
https://api.cepal.org/api/v1/indicator/2030/data?country=BOL&format=json
```

---

## 📋 Evidencias de Pruebas (Asserts)

Los archivos `data/silver/silver_validaciones.csv` y logs contienen el reporte completo de validaciones:

| ID       | Validación                              |
|----------|-----------------------------------------|
| EST-01   | Códigos de estudiante únicos            |
| EST-02   | Promedios en rango [0, 100]             |
| EST-03   | Asistencia en rango [0, 100]            |
| EST-04   | Estados válidos en todos los registros  |
| EST-05   | Sin nulos en promedio_gral              |
| CAL-01   | Notas en rango [0, 100]                 |
| CAL-02   | Sin nulos en asistencia                 |
| EGR-01   | Egresados tienen estudiante referenciado|
| EGR-02   | Campo binario empleabilidad válido      |
| CEP-01   | Sin nulos en valores CEPALSTAT          |
| CEP-02   | Años CEPALSTAT en rango válido          |

---

## 👥 Equipo

| Nombre | Rol |
|--------|-----|
| Gerardo Daniel Velásquez Camacho | Ingeniería de Datos / Gold Layer |
| Jorge Eduardo Aguilera Pantoja   | Visualización / Dashboard |

**Docente:** Ing. Nelson Huanca  
**Universidad:** UPDS — Tarija, 2026  
**Alineación:** ODS 8 — Trabajo Decente y Crecimiento Económico
