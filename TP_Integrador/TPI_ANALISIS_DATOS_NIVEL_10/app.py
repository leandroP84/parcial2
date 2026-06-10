
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

st.set_page_config(page_title="Informe de Gestión Académica", page_icon="📊", layout="wide")

@st.cache_data
def cargar_dataset():
    return pd.read_csv(Path("data/processed/dataset_limpio_estudiantes.csv"), parse_dates=["fecha_registro"])

df = cargar_dataset()

st.title("📊 Informe de Gestión Académica Interactivo")
st.caption("Trabajo Práctico Integrador - Introducción al Análisis de Datos")

with st.sidebar:
    st.header("🔎 Filtros")
    comisiones = st.multiselect("Comisión", sorted(df["comision"].unique()), default=sorted(df["comision"].unique()))
    estados = st.multiselect("Estado académico", sorted(df["estado_academico"].unique()), default=sorted(df["estado_academico"].unique()))
    riesgos = st.multiselect("Nivel de riesgo", sorted(df["nivel_riesgo"].unique()), default=sorted(df["nivel_riesgo"].unique()))
    turnos = st.multiselect("Turno", sorted(df["turno"].unique()), default=sorted(df["turno"].unique()))
    generos = st.multiselect("Género", sorted(df["genero"].unique()), default=sorted(df["genero"].unique()))
    min_fecha = df["fecha_registro"].min().date()
    max_fecha = df["fecha_registro"].max().date()
    rango_fechas = st.date_input("Rango de fechas", value=(min_fecha, max_fecha), min_value=min_fecha, max_value=max_fecha)
    promedio_min, promedio_max = st.slider("Promedio final", 0, 100, (0, 100))

if len(rango_fechas) == 2:
    f_ini, f_fin = rango_fechas
else:
    f_ini, f_fin = min_fecha, max_fecha

df_f = df[
    (df["comision"].isin(comisiones)) &
    (df["estado_academico"].isin(estados)) &
    (df["nivel_riesgo"].isin(riesgos)) &
    (df["turno"].isin(turnos)) &
    (df["genero"].isin(generos)) &
    (df["fecha_registro"].dt.date >= f_ini) &
    (df["fecha_registro"].dt.date <= f_fin) &
    (df["promedio_final"].between(promedio_min, promedio_max))
].copy()

st.subheader("Indicadores principales")
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Estudiantes", f"{len(df_f):,}")
c2.metric("Promedio general", f"{df_f['promedio_final'].mean():.1f}" if len(df_f) else "0")
c3.metric("Asistencia media", f"{df_f['asistencia_pct'].mean():.1f}%" if len(df_f) else "0%")
c4.metric("Riesgo alto", f"{(df_f['nivel_riesgo'].eq('Alto')).mean()*100:.1f}%" if len(df_f) else "0%")
c5.metric("Constancia media", f"{df_f['indice_constancia'].mean():.1f}" if len(df_f) else "0")

st.divider()

if len(df_f) == 0:
    st.warning("No hay datos para los filtros seleccionados.")
    st.stop()

tab1, tab2, tab3, tab4 = st.tabs(["📈 Rendimiento", "⚠️ Riesgo", "🏫 Comisiones", "📋 Datos filtrados"])

with tab1:
    col1, col2 = st.columns(2)
    with col1:
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.hist(df_f["promedio_final"], bins=20)
        ax.set_title("Distribución del promedio final")
        ax.set_xlabel("Promedio final")
        ax.set_ylabel("Cantidad")
        st.pyplot(fig)
    with col2:
        muestra = df_f.sample(min(len(df_f), 1200), random_state=1)
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.scatter(muestra["indice_constancia"], muestra["promedio_final"], alpha=0.5)
        ax.set_title("Constancia vs promedio final")
        ax.set_xlabel("Índice de constancia")
        ax.set_ylabel("Promedio final")
        st.pyplot(fig)

with tab2:
    col1, col2 = st.columns(2)
    with col1:
        conteo = df_f["nivel_riesgo"].value_counts()
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.bar(conteo.index, conteo.values)
        ax.set_title("Estudiantes por nivel de riesgo")
        ax.set_xlabel("Nivel de riesgo")
        ax.set_ylabel("Cantidad")
        st.pyplot(fig)
    with col2:
        grupos = [g["asistencia_pct"].values for _, g in df_f.groupby("nivel_riesgo")]
        etiquetas = list(df_f.groupby("nivel_riesgo").groups.keys())
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.boxplot(grupos, tick_labels=etiquetas)
        ax.set_title("Asistencia por nivel de riesgo")
        ax.set_xlabel("Nivel de riesgo")
        ax.set_ylabel("Asistencia (%)")
        st.pyplot(fig)

with tab3:
    resumen = df_f.groupby("comision", as_index=False).agg(
        estudiantes=("id_estudiante", "count"),
        promedio=("promedio_final", "mean"),
        asistencia=("asistencia_pct", "mean"),
        riesgo_promedio=("riesgo_score", "mean"),
        constancia=("indice_constancia", "mean")
    ).round(2)
    st.dataframe(resumen, use_container_width=True)
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.bar(resumen["comision"], resumen["riesgo_promedio"])
    ax.set_title("Riesgo promedio por comisión")
    ax.set_xlabel("Comisión")
    ax.set_ylabel("Riesgo promedio")
    st.pyplot(fig)

with tab4:
    st.dataframe(df_f, use_container_width=True)
    csv = df_f.to_csv(index=False).encode("utf-8-sig")
    st.download_button("⬇️ Descargar datos filtrados", csv, "datos_filtrados.csv", "text/csv")

st.divider()
st.subheader("Diagnóstico automático")
riesgo_alto = (df_f["nivel_riesgo"].eq("Alto")).mean() * 100
promedio = df_f["promedio_final"].mean()

if riesgo_alto >= 25:
    st.error(f"Alerta: el {riesgo_alto:.1f}% de los estudiantes filtrados está en riesgo alto. Se recomienda intervención temprana.")
elif promedio < 65:
    st.warning(f"El promedio general es {promedio:.1f}. Conviene reforzar tutorías y seguimiento de entregas.")
else:
    st.success("La situación general es aceptable, aunque se recomienda continuar monitoreando asistencia y constancia.")

st.markdown("""
### Propuestas de mejora
1. **Seguimiento temprano de riesgo:** contactar a estudiantes con riesgo alto, baja asistencia o muchas entregas tarde.
2. **Tutorías focalizadas:** priorizar comisiones con mayor riesgo promedio y menor índice de constancia.
""")
