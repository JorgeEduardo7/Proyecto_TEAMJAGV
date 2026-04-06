"""
============================================================
DASHBOARD - BI Educación Bolivia
Instituto Técnico Superior | Inteligencia de Negocios
============================================================
Ejecutar: streamlit run dashboard/app.py
============================================================
"""

import os
import sys
import subprocess
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st
from datetime import datetime

# ── Configuración de página ──────────────────────────────────
st.set_page_config(
    page_title="BI Educación Bolivia",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Colores institucionales ──────────────────────────────────
COLOR_PRIMARY   = "#1B4F72"
COLOR_SECONDARY = "#2E86C1"
COLOR_SUCCESS   = "#1E8449"
COLOR_WARNING   = "#D4AC0D"
COLOR_DANGER    = "#C0392B"
COLOR_LIGHT     = "#EBF5FB"

# ── CSS personalizado ────────────────────────────────────────
st.markdown("""
<style>
    .main { background-color: #F8F9FA; }
    .stMetric { 
        background: white; 
        padding: 1rem; 
        border-radius: 8px; 
        border-left: 4px solid #2E86C1;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .metric-ok    { border-left-color: #1E8449 !important; }
    .metric-warn  { border-left-color: #D4AC0D !important; }
    .metric-bad   { border-left-color: #C0392B !important; }
    h1 { color: #1B4F72; }
    h2 { color: #2E86C1; }
    .story-box {
        background: #EBF5FB;
        border-left: 4px solid #2E86C1;
        padding: 1rem 1.5rem;
        border-radius: 0 8px 8px 0;
        margin: 1rem 0;
        font-size: 0.95rem;
    }
    .kpi-card {
        background: white;
        padding: 1.2rem;
        border-radius: 10px;
        text-align: center;
        box-shadow: 0 2px 8px rgba(0,0,0,0.12);
        margin: 0.5rem;
    }
    .alert-info { 
        background: #D6EAF8; 
        padding: 0.8rem 1rem; 
        border-radius: 6px; 
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)


# ── Cargar datos ─────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GOLD_DIR = os.path.join(BASE_DIR, 'data', 'gold')

@st.cache_data(ttl=300)
def cargar_datos():
    """Carga todos los archivos Gold. Si no existen, ejecuta el pipeline."""
    archivos_necesarios = [
        'gold_kpis.csv',
        'gold_dim_estudiante.csv',
        'gold_analisis_carrera.csv',
        'gold_hecho_empleabilidad.csv',
        'gold_hecho_desercion.csv',
        'gold_tendencia_empleabilidad.csv',
        'gold_dim_carrera.csv',
    ]

    # Verificar si existen los archivos Gold
    faltantes = [f for f in archivos_necesarios
                 if not os.path.exists(os.path.join(GOLD_DIR, f))]

    if faltantes:
        # Intentar ejecutar el pipeline automáticamente
        try:
            silver_py = os.path.join(BASE_DIR, 'silver', 'silver_transformacion.py')
            bronze_py = os.path.join(BASE_DIR, 'bronze', 'bronze_ingesta.py')
            gold_py   = os.path.join(BASE_DIR, 'gold', 'gold_modelado.py')
            subprocess.run([sys.executable, bronze_py], check=False, timeout=30)
            subprocess.run([sys.executable, silver_py], check=False, timeout=30)
            subprocess.run([sys.executable, gold_py],   check=False, timeout=30)
        except Exception as e:
            st.error(f"⚠️ No se pudo ejecutar el pipeline automáticamente: {e}")
            st.info("Ejecuta manualmente: `python bronze/bronze_ingesta.py` → `python silver/silver_transformacion.py` → `python gold/gold_modelado.py`")
            st.stop()

    dfs = {}
    for f in archivos_necesarios:
        nombre = f.replace('gold_', '').replace('.csv', '')
        ruta = os.path.join(GOLD_DIR, f)
        if os.path.exists(ruta):
            dfs[nombre] = pd.read_csv(ruta, encoding='utf-8-sig')
    return dfs


# ============================================================
# SIDEBAR
# ============================================================

def render_sidebar(dfs):
    with st.sidebar:
        st.image("https://upload.wikimedia.org/wikipedia/commons/thumb/8/84/Flag_of_Bolivia.svg/200px-Flag_of_Bolivia.svg.png",
                 width=80)
        st.title(" BI Educación")
        st.caption("Instituto Técnico Superior Bolivia")
        st.divider()

        st.subheader(" Filtros")

        # Filtro año
        años_disponibles = sorted(dfs['dim_estudiante']['año_ingreso'].dropna().unique().astype(int).tolist())
        años_sel = st.multiselect("Año de ingreso", años_disponibles,
                                   default=años_disponibles)

        # Filtro carrera
        carreras = sorted(dfs['analisis_carrera']['nombre_carrera'].unique().tolist())
        carreras_sel = st.multiselect("Carrera", carreras, default=carreras)

        # Filtro género
        generos = dfs['dim_estudiante']['genero'].dropna().unique().tolist()
        genero_sel = st.multiselect("Género", generos, default=generos)

        st.divider()
        st.caption(f"🕐 Actualizado: {datetime.now().strftime('%d/%m/%Y %H:%M')}")
        st.caption("ODS 8 | Trabajo Decente y Crecimiento Económico")

    return años_sel, carreras_sel, genero_sel


# ============================================================
# PÁGINA 1: RESUMEN EJECUTIVO
# ============================================================

def pagina_resumen(dfs, filtros):
    años_sel, carreras_sel, genero_sel = filtros

    # Header storytelling
    st.markdown("""
    <div class="story-box">
     <strong>Contexto:</strong> El Instituto Técnico Superior Bolivia enfrenta la "paradoja de los datos": 
    genera información valiosa cada semestre, pero no la convierte en conocimiento estratégico. 
    Este dashboard es la <em>brújula digital</em> que permite navegar hacia la empleabilidad sostenible de nuestros egresados.
    </div>
    """, unsafe_allow_html=True)

    st.header("Panel Ejecutivo — KPIs Estratégicos")

    # ── KPIs principales ─────────────────────────────────────
    df_kpi = dfs['kpis']

    col1, col2, col3, col4 = st.columns(4)

    def render_kpi(col, row):
        valor  = float(row['valor'])
        meta   = float(row['meta'])
        nombre = row['nombre']
        unidad = row['unidad']
        estado = row['estado']

        delta_val  = round(valor - meta, 1)
        delta_str  = f"{delta_val:+.1f}pp vs meta"
        delta_color = "normal" if '✅' in estado else "inverse"

        col.metric(
            label=nombre,
            value=f"{valor:.1f}{unidad}",
            delta=delta_str,
            delta_color=delta_color
        )

    with col1:
        row = df_kpi[df_kpi['kpi_id'] == 'KPI-01'].iloc[0]
        render_kpi(col1, row)

    with col2:
        row = df_kpi[df_kpi['kpi_id'] == 'KPI-02'].iloc[0]
        # Invertir lógica: menor es mejor para deserción
        valor = float(row['valor'])
        meta  = float(row['meta'])
        delta = round(valor - meta, 1)
        col2.metric("Tasa de Deserción", f"{valor:.1f}%",
                    delta=f"{delta:+.1f}pp vs meta",
                    delta_color="inverse" if delta > 0 else "normal")

    with col3:
        row = df_kpi[df_kpi['kpi_id'] == 'KPI-03'].iloc[0]
        render_kpi(col3, row)

    with col4:
        row = df_kpi[df_kpi['kpi_id'] == 'OKR-01'].iloc[0]
        col4.metric("OKR: Cultura de Datos", f"{float(row['valor']):.0f}%",
                    delta="del objetivo anual",
                    delta_color="off")

    st.divider()

    # ── Gráficos resumen ──────────────────────────────────────
    col_a, col_b = st.columns([1.2, 1])

    with col_a:
        st.subheader(" Composición Estudiantil por Carrera")
        df_car = dfs['analisis_carrera'].copy()
        if carreras_sel:
            df_car = df_car[df_car['nombre_carrera'].isin(carreras_sel)]

        fig = px.bar(
            df_car.sort_values('total_estudiantes', ascending=True),
            x='total_estudiantes', y='nombre_carrera',
            color='area_conocimiento', orientation='h',
            color_discrete_sequence=px.colors.qualitative.Bold,
            labels={'total_estudiantes':'Total Estudiantes',
                    'nombre_carrera':'Carrera',
                    'area_conocimiento':'Área'},
            title='Estudiantes matriculados por carrera'
        )
        fig.update_layout(height=350, plot_bgcolor='white',
                          paper_bgcolor='white', showlegend=True)
        st.plotly_chart(fig, use_container_width=True)

    with col_b:
        st.subheader(" Estado Estudiantil")
        df_est = dfs['dim_estudiante'].copy()
        if años_sel:
            df_est = df_est[df_est['año_ingreso'].isin(años_sel)]
        if genero_sel:
            df_est = df_est[df_est['genero'].isin(genero_sel)]

        estado_counts = df_est['estado'].value_counts()
        fig2 = go.Figure(go.Pie(
            labels=estado_counts.index,
            values=estado_counts.values,
            hole=0.5,
            marker_colors=[COLOR_SUCCESS, COLOR_SECONDARY, COLOR_DANGER, COLOR_WARNING],
            textinfo='label+percent'
        ))
        fig2.update_layout(
            height=350,
            title='Distribución de estados estudiantiles',
            showlegend=True,
            paper_bgcolor='white'
        )
        st.plotly_chart(fig2, use_container_width=True)

    # ── Insight narrativo ─────────────────────────────────────
    df_est_full = dfs['dim_estudiante']
    pct_des = round(len(df_est_full[df_est_full['estado']=='Desertor']) / len(df_est_full) * 100, 1)
    pct_tic = round(len(df_est_full[df_est_full['carrera_es_tic']==1]) / len(df_est_full) * 100, 1)

    st.markdown(f"""
    <div class="story-box">
     <strong>Insight estratégico:</strong> El <strong>{pct_des}%</strong> de estudiantes abandona sus estudios, 
    lo que representa un costo institucional significativo. Paralelamente, el <strong>{pct_tic}%</strong> de 
    la matrícula pertenece a carreras TIC — el área con mayor demanda en el mercado boliviano. 
    Focalizarse en retener a estos estudiantes tiene el mayor impacto potencial en empleabilidad.
    </div>
    """, unsafe_allow_html=True)


# ============================================================
# PÁGINA 2: ANÁLISIS DE EMPLEABILIDAD
# ============================================================

def pagina_empleabilidad(dfs, filtros):
    años_sel, carreras_sel, _ = filtros

    st.header(" Análisis de Empleabilidad — ODS 8")

    st.markdown("""
    <div class="story-box">
     <strong>Pregunta de negocio:</strong> ¿Cuántos de nuestros egresados consiguen empleo en su área 
    dentro de los 6 meses? ¿Cuáles son las carreras con mejor inserción laboral? 
    Aquí comparamos nuestro desempeño interno con el contexto macroeconómico de Bolivia (CEPALSTAT).
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader(" Empleabilidad por Carrera")
        df_car = dfs['analisis_carrera'].copy()
        if carreras_sel:
            df_car = df_car[df_car['nombre_carrera'].isin(carreras_sel)]

        fig = px.bar(
            df_car.sort_values('tasa_egreso_pct', ascending=False),
            x='nombre_carrera', y='tasa_egreso_pct',
            color='es_tic',
            color_discrete_map={1: COLOR_SECONDARY, 0: COLOR_WARNING},
            labels={'nombre_carrera':'Carrera','tasa_egreso_pct':'Tasa Egreso (%)','es_tic':'Carrera TIC'},
            title='Tasa de egreso por carrera (%)'
        )
        fig.add_hline(y=70, line_dash='dash', line_color='green',
                      annotation_text='Meta: 70%', annotation_position='top right')
        fig.update_layout(xaxis_tickangle=-35, height=380, plot_bgcolor='white',
                          paper_bgcolor='white')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("🌐 Contexto: Desempleo Juvenil Bolivia (CEPALSTAT)")
        df_cep = dfs.get('tendencia_empleabilidad', pd.DataFrame())

        if not df_cep.empty and 'desempleo_juvenil_pct' in df_cep.columns:
            df_cep_plot = df_cep.dropna(subset=['desempleo_juvenil_pct'])
            fig2 = go.Figure()
            fig2.add_trace(go.Scatter(
                x=df_cep_plot['año_egreso'],
                y=df_cep_plot['desempleo_juvenil_pct'],
                mode='lines+markers+text',
                name='Desempleo Juvenil Bolivia',
                line=dict(color=COLOR_DANGER, width=3),
                marker=dict(size=8),
                text=df_cep_plot['desempleo_juvenil_pct'].round(1).astype(str) + '%',
                textposition='top center'
            ))
            fig2.update_layout(
                title='Tasa de Desocupación Juvenil Bolivia — Fuente: CEPALSTAT',
                xaxis_title='Año',
                yaxis_title='Tasa (%)',
                height=380,
                plot_bgcolor='white',
                paper_bgcolor='white'
            )
            st.plotly_chart(fig2, use_container_width=True)
        else:
            # Mostrar datos de CEPALSTAT embebidos directamente
            datos_cep = pd.DataFrame({
                'año': [2015,2016,2017,2018,2019,2020,2021,2022,2023],
                'desempleo_juvenil_pct': [8.9,9.2,8.7,8.1,7.8,14.3,11.2,9.5,8.6]
            })
            fig2 = px.line(datos_cep, x='año', y='desempleo_juvenil_pct',
                           markers=True, title='Desempleo Juvenil Bolivia — CEPALSTAT',
                           color_discrete_sequence=[COLOR_DANGER])
            fig2.update_layout(height=380, plot_bgcolor='white', paper_bgcolor='white')
            st.plotly_chart(fig2, use_container_width=True)

    # ── Análisis por sector ───────────────────────────────────
    st.subheader("🏭 Distribución de Egresados por Sector Laboral")
    df_hecho = dfs['hecho_empleabilidad'].copy()

    if not df_hecho.empty:
        col3, col4 = st.columns([1, 1.5])

        with col3:
            df_emp = dfs['hecho_empleabilidad']
            total  = len(df_emp)
            empl   = int(df_emp['empleado'].sum()) if 'empleado' in df_emp.columns else 0
            tic    = int(df_emp['empleado_area_tic'].sum()) if 'empleado_area_tic' in df_emp.columns else 0

            st.markdown(f"""
            <div class="kpi-card">
                <h2 style="color:{COLOR_SUCCESS}">{empl}/{total}</h2>
                <p>Egresados empleados en ≤6 meses</p>
            </div>
            <div class="kpi-card">
                <h2 style="color:{COLOR_SECONDARY}">{tic}/{empl if empl > 0 else 1}</h2>
                <p>Empleados en sector TIC</p>
            </div>
            """, unsafe_allow_html=True)

        with col4:
            salarios = df_hecho[df_hecho['salario_mensual_bs'].notna()]
            if not salarios.empty:
                fig3 = px.histogram(salarios, x='salario_mensual_bs', nbins=8,
                                    color_discrete_sequence=[COLOR_SECONDARY],
                                    title='Distribución de Salarios (Bs)',
                                    labels={'salario_mensual_bs':'Salario Mensual (Bs)'})
                fig3.add_vline(x=salarios['salario_mensual_bs'].median(),
                               line_dash='dash', line_color=COLOR_DANGER,
                               annotation_text=f"Mediana: Bs {salarios['salario_mensual_bs'].median():.0f}")
                fig3.update_layout(height=280, plot_bgcolor='white', paper_bgcolor='white')
                st.plotly_chart(fig3, use_container_width=True)


# ============================================================
# PÁGINA 3: ANÁLISIS DE DESERCIÓN
# ============================================================

def pagina_desercion(dfs, filtros):
    _, carreras_sel, genero_sel = filtros

    st.header(" Análisis de Deserción — Identificación Temprana de Riesgo")

    st.markdown("""
    <div class="story-box">
     <strong>Pregunta crítica:</strong> ¿Quiénes son los estudiantes en riesgo de abandonar sus estudios? 
    Identificar patrones tempranamente permite intervenir antes de perder al estudiante. 
    Cada deserción es una oportunidad de formación profesional perdida para Bolivia.
    </div>
    """, unsafe_allow_html=True)

    df_car = dfs['analisis_carrera'].copy()
    df_est = dfs['dim_estudiante'].copy()
    df_des = dfs['hecho_desercion'].copy() if 'hecho_desercion' in dfs else pd.DataFrame()

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📉 Tasa de Deserción por Carrera")
        if carreras_sel:
            df_car = df_car[df_car['nombre_carrera'].isin(carreras_sel)]

        df_car_s = df_car.sort_values('tasa_desercion_pct', ascending=False)
        colores   = [COLOR_DANGER if x >= 20 else COLOR_WARNING if x >= 10 else COLOR_SUCCESS
                     for x in df_car_s['tasa_desercion_pct']]

        fig = go.Figure(go.Bar(
            x=df_car_s['nombre_carrera'],
            y=df_car_s['tasa_desercion_pct'],
            marker_color=colores,
            text=df_car_s['tasa_desercion_pct'].round(1).astype(str) + '%',
            textposition='outside'
        ))
        fig.add_hline(y=15, line_dash='dash', line_color='orange',
                      annotation_text='Límite aceptable: 15%')
        fig.update_layout(xaxis_tickangle=-35, height=380,
                          yaxis_title='Tasa Deserción (%)',
                          plot_bgcolor='white', paper_bgcolor='white')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("👥 Perfil del Desertor vs Egresado")

        df_activos   = df_est[df_est['estado'] == 'Activo'][['promedio_gral','asistencia_pct','estado']]
        df_egresados = df_est[df_est['estado'] == 'Egresado'][['promedio_gral','asistencia_pct','estado']]
        df_desertores = df_est[df_est['estado'] == 'Desertor'][['promedio_gral','asistencia_pct','estado']]
        df_scatter = pd.concat([df_activos, df_egresados, df_desertores])

        fig2 = px.scatter(df_scatter, x='asistencia_pct', y='promedio_gral',
                          color='estado',
                          color_discrete_map={
                              'Desertor':  COLOR_DANGER,
                              'Egresado':  COLOR_SUCCESS,
                              'Activo':    COLOR_SECONDARY
                          },
                          title='Promedio vs Asistencia por estado',
                          labels={'asistencia_pct':'Asistencia (%)',
                                  'promedio_gral':'Promedio General',
                                  'estado':'Estado'})
        fig2.add_vrect(x0=0, x1=60, fillcolor='red', opacity=0.05,
                       annotation_text='Zona de riesgo', annotation_position='top left')
        fig2.add_hrect(y0=0, y1=50, fillcolor='orange', opacity=0.05)
        fig2.update_layout(height=380, plot_bgcolor='white', paper_bgcolor='white')
        st.plotly_chart(fig2, use_container_width=True)

    # ── Tabla de riesgo ───────────────────────────────────────
    st.subheader("⚠️ Estudiantes en Zona de Riesgo (Activos con Bajo Rendimiento)")
    df_riesgo = df_est[
        (df_est['estado'] == 'Activo') &
        ((df_est['promedio_gral'] < 55) | (df_est['asistencia_pct'] < 65))
    ][['codigo_est','nombre_completo','genero','ciudad_origen',
       'promedio_gral','asistencia_pct','año_ingreso']].copy()

    df_riesgo['nivel_riesgo'] = df_riesgo.apply(
        lambda r: '🔴 Alto' if r['promedio_gral'] < 45 or r['asistencia_pct'] < 50
                  else '🟡 Medio', axis=1
    )

    if len(df_riesgo) > 0:
        st.dataframe(
            df_riesgo.style.applymap(
                lambda v: 'background-color: #FADBD8' if '🔴' in str(v) else
                          'background-color: #FEF9E7' if '🟡' in str(v) else '',
                subset=['nivel_riesgo']
            ),
            use_container_width=True, height=250
        )
        st.info(f"🔔 {len(df_riesgo)} estudiantes activos requieren atención. Intervención temprana = retención.")
    else:
        st.success("✅ No hay estudiantes activos en zona de riesgo crítico.")


# ============================================================
# PÁGINA 4: CEPALSTAT Y CONTEXTO ODS
# ============================================================

def pagina_contexto_ods(dfs):
    st.header("🌎 Contexto Regional — CEPALSTAT & ODS 8")

    st.markdown("""
    <div class="story-box">
    🌐 <strong>Alineación ODS 8:</strong> Trabajo Decente y Crecimiento Económico. 
    La institución no opera en el vacío: su desempeño debe leerse en el contexto del mercado laboral boliviano 
    y las tendencias regionales de América Latina reportadas por la CEPAL.
    </div>
    """, unsafe_allow_html=True)

    # Datos CEPALSTAT embebidos (robustez)
    datos_cep = pd.DataFrame({
        'año': [2015,2016,2017,2018,2019,2020,2021,2022,2023],
        'desempleo_juvenil_pct': [8.9,9.2,8.7,8.1,7.8,14.3,11.2,9.5,8.6],
        'pib_percapita_usd': [3124,3105,3393,3549,3552,3166,3582,3801,3756]
    })

    col1, col2 = st.columns(2)

    with col1:
        st.subheader(" Desempleo Juvenil Bolivia (2015-2023)")
        st.caption("Fuente: CEPALSTAT — Comisión Económica para América Latina y el Caribe")

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=datos_cep['año'], y=datos_cep['desempleo_juvenil_pct'],
            fill='tozeroy', fillcolor='rgba(192,57,43,0.15)',
            line=dict(color=COLOR_DANGER, width=3),
            mode='lines+markers+text',
            text=datos_cep['desempleo_juvenil_pct'].astype(str) + '%',
            textposition='top center',
            name='Desempleo juvenil (%)'
        ))
        fig.add_annotation(x=2020, y=14.3, text='⚡ Impacto COVID-19',
                           showarrow=True, arrowhead=2, ax=60, ay=-40,
                           font=dict(color=COLOR_DANGER))
        fig.update_layout(
            height=380, xaxis_title='Año', yaxis_title='Tasa (%)',
            plot_bgcolor='white', paper_bgcolor='white',
            showlegend=False
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("💰 PIB per Cápita Bolivia (2015-2023)")
        st.caption("Fuente: CEPALSTAT — Indicador de desarrollo económico")

        fig2 = go.Figure()
        fig2.add_trace(go.Bar(
            x=datos_cep['año'], y=datos_cep['pib_percapita_usd'],
            marker_color=[COLOR_SECONDARY if v >= 3500 else COLOR_WARNING for v in datos_cep['pib_percapita_usd']],
            text=['$'+str(v) for v in datos_cep['pib_percapita_usd']],
            textposition='outside',
            name='PIB per cápita (USD)'
        ))
        fig2.update_layout(
            height=380, xaxis_title='Año', yaxis_title='USD',
            plot_bgcolor='white', paper_bgcolor='white'
        )
        st.plotly_chart(fig2, use_container_width=True)

    # ── ODS Gauge ─────────────────────────────────────────────
    st.subheader(" Indicadores de Avance ODS 8")
    df_kpi = dfs['kpis']

    col3, col4, col5 = st.columns(3)

    def gauge(col, titulo, valor, meta, min_v=0, max_v=100, color=None):
        if color is None:
            color = COLOR_SUCCESS if valor >= meta else COLOR_WARNING
        fig = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=valor,
            delta={'reference': meta, 'relative': False,
                   'valueformat': '.1f', 'suffix': '%'},
            title={'text': titulo, 'font': {'size': 14}},
            gauge={
                'axis': {'range': [min_v, max_v]},
                'bar': {'color': color},
                'steps': [
                    {'range': [min_v, meta*0.6],   'color': '#FADBD8'},
                    {'range': [meta*0.6, meta],     'color': '#FEF9E7'},
                    {'range': [meta, max_v],         'color': '#D5F5E3'},
                ],
                'threshold': {
                    'line': {'color': 'black', 'width': 3},
                    'thickness': 0.75,
                    'value': meta
                }
            },
            number={'suffix': '%', 'font': {'size': 28}}
        ))
        fig.update_layout(height=280, paper_bgcolor='white')
        col.plotly_chart(fig, use_container_width=True)

    kpi1_val = float(df_kpi[df_kpi['kpi_id'] == 'KPI-01']['valor'].values[0])
    kpi2_val = float(df_kpi[df_kpi['kpi_id'] == 'KPI-02']['valor'].values[0])
    kpi3_val = float(df_kpi[df_kpi['kpi_id'] == 'KPI-03']['valor'].values[0])

    gauge(col3, "KPI-01: Empleabilidad", kpi1_val, 70)
    gauge(col4, "KPI-02: Deserción (menor=mejor)", kpi2_val, 15,
          color=COLOR_SUCCESS if kpi2_val <= 15 else COLOR_DANGER)
    gauge(col5, "KPI-03: Egresados en TIC", kpi3_val, 50)

    st.markdown("""
    <div class="story-box">
    📌 <strong>Conclusión estratégica:</strong> El desempleo juvenil en Bolivia (CEPALSTAT) sigue siendo 
    superior al promedio latinoamericano. La institución puede convertirse en un agente de cambio real 
    fortaleciendo las competencias digitales que el mercado demanda, especialmente en el sector TIC.
    </div>
    """, unsafe_allow_html=True)


# ============================================================
# PÁGINA 5: DICCIONARIO DE DATOS
# ============================================================

def pagina_diccionario():
    st.header(" Diccionario de Datos")

    st.markdown("""
    <div class="story-box">
     Documentación técnica de las fuentes de datos integradas en la Arquitectura Medallón.
    </div>
    """, unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["📂 Fuentes Internas (SQL)", "🌐 Fuentes Externas (CEPALSTAT)", "⭐ Esquema Estrella"])

    with tab1:
        st.markdown("### Sistema Académico Interno — SQL Server")
        data = {
            'Tabla': ['Estudiantes']*6 + ['Calificaciones']*4 + ['Egresados']*5,
            'Campo': ['codigo_est','nombre','estado','promedio_gral','asistencia_pct','ciudad_origen',
                      'materia','semestre','nota','asistencia_pct',
                      'empresa_trabajo','sector_empresa','salario_mensual_bs','meses_para_empleo','empleado_area_tic'],
            'Tipo': ['VARCHAR(20)','VARCHAR(80)','VARCHAR(20)','DECIMAL(4,2)','DECIMAL(5,2)','VARCHAR(60)',
                     'VARCHAR(100)','INT','DECIMAL(4,2)','DECIMAL(5,2)',
                     'VARCHAR(120)','VARCHAR(80)','DECIMAL(10,2)','INT','BIT'],
            'Descripción': [
                'Código único de identificación del estudiante',
                'Nombre(s) del estudiante',
                'Estado académico: Activo/Egresado/Desertor/Suspendido',
                'Promedio general acumulado [0-100]',
                'Porcentaje de asistencia a clases [0-100]',
                'Ciudad de procedencia del estudiante',
                'Nombre de la materia cursada',
                'Número de semestre (1-10)',
                'Calificación obtenida [0-100]',
                'Asistencia en la materia específica [0-100]',
                'Nombre de la empresa empleadora',
                'Sector económico de la empresa',
                'Salario mensual en Bolivianos',
                'Meses transcurridos hasta conseguir empleo',
                '1 si trabaja en área TIC, 0 en caso contrario'
            ]
        }
        st.dataframe(pd.DataFrame(data), use_container_width=True, height=400)

    with tab2:
        st.markdown("### CEPALSTAT — API Externa")
        data2 = {
            'Indicador': ['Tasa de desocupación juvenil','PIB per cápita'],
            'Código CEPALSTAT': ['2030','1'],
            'Unidad': ['%','USD corrientes'],
            'País': ['Bolivia','Bolivia'],
            'Período': ['2015-2023','2015-2023'],
            'Uso en el proyecto': [
                'Contextualizar empleabilidad institucional vs mercado laboral',
                'Indicador de desarrollo económico regional ODS 8'
            ]
        }
        st.dataframe(pd.DataFrame(data2), use_container_width=True)
        st.caption("URL API: https://api.cepal.org/api/v1/indicator/{codigo}/data?country=BOL&format=json")

    with tab3:
        st.markdown("### Esquema Estrella — Capa Gold (Data Warehouse)")
        st.image("https://mermaid.ink/img/pako:eNp9kc1qwzAQhF9F7DmFvIAP_YE0hUJpKLQUQg7bdeMKW3aQ5EAIefcqjhOcw-oo7c7szqKdEDpFKEBp76LTzmhgkIOG5nJNmVqzpLNGN8HZ9-lyvHiW-GY7PfAv_TcRvh2YtnBotG4sYJTCLLX3QeWCcWzYQ2kMPM4j3Q4KoHaWwdblBJrqZioaxvUjN-fUDgUl9p_GxBgfU_x4MXiH8r6w4n3V7ysFQ0SXZjxQiN16hF97m0j3kTPqzST3n0G0GLBGMM3HuM6OQP3jJbmqIabFxZ5rW_Ddc78_ooP3OqY_E-sn-f7qx3Vxf5JBz_AEO5mXw?type=png",
                 caption="Esquema Estrella: HechoEmpleabilidad conectado a dimensiones")
        
        dimensiones = {
            'Tabla': ['HechoEmpleabilidad','HechoDesercion','DimEstudiante','DimCarrera','DimTiempo','DimEmpresa'],
            'Tipo': ['Hecho','Hecho','Dimensión','Dimensión','Dimensión','Dimensión'],
            'Descripción': [
                'Registro de inserción laboral de egresados con KPIs de empleabilidad',
                'Registro de abandono de estudios con contexto académico',
                'Atributos descriptivos de cada estudiante',
                'Atributos de cada carrera ofertada',
                'Período académico (año + semestre)',
                'Empresas empleadoras de egresados'
            ],
            'Clave primaria': ['id_hecho','id_hecho','id_dim_estudiante','id_dim_carrera','id_tiempo','id_dim_empresa']
        }
        st.dataframe(pd.DataFrame(dimensiones), use_container_width=True)


# ============================================================
# MAIN
# ============================================================

def main():
    dfs = cargar_datos()

    # Navegación
    paginas = {
        " Resumen Ejecutivo":     "resumen",
        " Empleabilidad":         "empleabilidad",
        " Deserción":             "desercion",
        " Contexto ODS & CEPAL":  "contexto",
        " Diccionario de Datos":  "diccionario",
    }

    # Header principal
    st.markdown(f"""
    <div style="background:linear-gradient(135deg,{COLOR_PRIMARY},{COLOR_SECONDARY});
                padding:1.5rem 2rem; border-radius:12px; margin-bottom:1.5rem; color:white;">
        <h1 style="color:white;margin:0"> BI Educación Bolivia</h1>
        <p style="color:#AED6F1;margin:0.3rem 0 0 0">
        Instituto Técnico Superior | Dashboard de Inteligencia de Negocios | ODS 8
        </p>
    </div>
    """, unsafe_allow_html=True)

    filtros = render_sidebar(dfs)

    pagina_sel = st.sidebar.radio("Navegar a:", list(paginas.keys()))

    match paginas[pagina_sel]:
        case "resumen":
            pagina_resumen(dfs, filtros)
        case "empleabilidad":
            pagina_empleabilidad(dfs, filtros)
        case "desercion":
            pagina_desercion(dfs, filtros)
        case "contexto":
            pagina_contexto_ods(dfs)
        case "diccionario":
            pagina_diccionario()


if __name__ == '__main__':
    main()
