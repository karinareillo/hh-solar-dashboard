import streamlit as st
import pandas as pd
import plotly.express as px

# ============================================
# CONFIGURACIÓN DE PÁGINA
# ============================================
st.set_page_config(
    page_title="H&H Solar - Dashboard Ejecutivo",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================
# ESTILO EJECUTIVO
# ============================================
st.markdown("""
    <style>
    .stApp {
        background-color: #0F1621;
    }
    [data-testid="stMetric"] {
        background-color: #1B2635;
        border: 1px solid #2C3E50;
        border-radius: 10px;
        padding: 15px;
    }
    [data-testid="stMetricValue"] {
        color: #00C896;
        font-weight: 700;
    }
    [data-testid="stMetricLabel"] {
        color: #B0BEC5;
    }
    h1, h2, h3 {
        color: #ECEFF1;
        font-family: 'Segoe UI', sans-serif;
    }
    section[data-testid="stSidebar"] {
        background-color: #1B2635;
    }
    </style>
""", unsafe_allow_html=True)

PALETA = ["#00C896", "#1B6FA8", "#F2A93B", "#E85D5D", "#7B61FF", "#4CAF50"]

# ============================================
# ENCABEZADO
# ============================================
st.title("Sistema Inteligente de Gestión Solar")
st.subheader("H&H Solar — Panel Ejecutivo")
st.markdown("---")

# ============================================
# CARGA DE DATOS
# ============================================
data = pd.read_csv("datos_hh_solar.csv")
data["Fecha"] = pd.to_datetime(data["Fecha"])
data["Mes"] = data["Fecha"].dt.to_period("M").astype(str)

# ============================================
# BARRA LATERAL — FILTROS
# ============================================
st.sidebar.header("Filtros")

municipios_sel = st.sidebar.multiselect(
    "Municipio",
    options=sorted(data["Municipio"].unique()),
    default=sorted(data["Municipio"].unique())
)

tipo_sel = st.sidebar.multiselect(
    "Tipo de Cliente",
    options=data["Tipo_Cliente"].unique(),
    default=data["Tipo_Cliente"].unique()
)

estado_sel = st.sidebar.multiselect(
    "Estado del Proyecto",
    options=data["Estado"].unique(),
    default=data["Estado"].unique()
)

data_filtrada = data[
    data["Municipio"].isin(municipios_sel) &
    data["Tipo_Cliente"].isin(tipo_sel) &
    data["Estado"].isin(estado_sel)
]

# ============================================
# KPIs PRINCIPALES
# ============================================
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Instalaciones", f"{data_filtrada['Instalaciones'].sum():,}")
col2.metric("Ingresos Totales", f"${data_filtrada['Ingresos'].sum():,}")
col3.metric("kW Instalados", f"{data_filtrada['kW_Instalados'].sum():,.1f}")
col4.metric("Municipios Activos", data_filtrada["Municipio"].nunique())

st.markdown("---")

# ============================================
# FILA 1 — INSTALACIONES E INGRESOS POR MUNICIPIO
# ============================================
col5, col6 = st.columns(2)

with col5:
    resumen_municipio = data_filtrada.groupby("Municipio", as_index=False)["Instalaciones"].sum()
    fig1 = px.bar(
        resumen_municipio, x="Municipio", y="Instalaciones",
        title="Instalaciones por Municipio",
        color="Municipio", color_discrete_sequence=PALETA
    )
    fig1.update_layout(
        plot_bgcolor="#0F1621", paper_bgcolor="#0F1621",
        font_color="#ECEFF1", showlegend=False
    )
    st.plotly_chart(fig1, use_container_width=True)

with col6:
    resumen_ingresos = data_filtrada.groupby("Municipio", as_index=False)["Ingresos"].sum()
    fig2 = px.pie(
        resumen_ingresos, names="Municipio", values="Ingresos",
        title="Distribución de Ingresos",
        color_discrete_sequence=PALETA, hole=0.4
    )
    fig2.update_layout(
        plot_bgcolor="#0F1621", paper_bgcolor="#0F1621",
        font_color="#ECEFF1"
    )
    st.plotly_chart(fig2, use_container_width=True)

# ============================================
# FILA 2 — TENDENCIA DE INGRESOS POR MES
# ============================================
st.markdown("---")
tendencia = data_filtrada.groupby("Mes", as_index=False)["Ingresos"].sum().sort_values("Mes")
fig3 = px.line(
    tendencia, x="Mes", y="Ingresos",
    title="Tendencia de Ingresos por Mes",
    markers=True, color_discrete_sequence=[PALETA[0]]
)
fig3.update_layout(
    plot_bgcolor="#0F1621", paper_bgcolor="#0F1621",
    font_color="#ECEFF1"
)
st.plotly_chart(fig3, use_container_width=True)

# ============================================
# FILA 3 — DISTRIBUCIÓN POR TIPO DE CLIENTE
# ============================================
col7, col8 = st.columns(2)

with col7:
    resumen_tipo = data_filtrada.groupby("Tipo_Cliente", as_index=False)["Ingresos"].sum()
    fig4 = px.bar(
        resumen_tipo, x="Tipo_Cliente", y="Ingresos",
        title="Ingresos por Tipo de Cliente",
        color="Tipo_Cliente", color_discrete_sequence=PALETA
    )
    fig4.update_layout(
        plot_bgcolor="#0F1621", paper_bgcolor="#0F1621",
        font_color="#ECEFF1", showlegend=False
    )
    st.plotly_chart(fig4, use_container_width=True)

with col8:
    resumen_estado = data_filtrada["Estado"].value_counts().reset_index()
    resumen_estado.columns = ["Estado", "Cantidad"]
    fig5 = px.pie(
        resumen_estado, names="Estado", values="Cantidad",
        title="Estado de los Proyectos",
        color_discrete_sequence=PALETA, hole=0.4
    )
    fig5.update_layout(
        plot_bgcolor="#0F1621", paper_bgcolor="#0F1621",
        font_color="#ECEFF1"
    )
    st.plotly_chart(fig5, use_container_width=True)

# ============================================
# TABLA DE DATOS
# ============================================
st.markdown("---")
st.subheader("Detalle de Datos")
st.dataframe(
    data_filtrada.drop(columns=["Mes"]),
    use_container_width=True,
    hide_index=True
)

st.download_button(
    label="Descargar datos (CSV)",
    data=data_filtrada.drop(columns=["Mes"]).to_csv(index=False).encode("utf-8"),
    file_name="hh_solar_datos.csv",
    mime="text/csv"
)