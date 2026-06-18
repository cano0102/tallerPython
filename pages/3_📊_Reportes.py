import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from datetime import date, timedelta
import io

st.set_page_config(page_title="Reportes", page_icon="📊", layout="wide")
st.title("📊 Dashboards y Reportes")

# ── Imagen de encabezado ──────────────────────────────────────────────────────
st.image(
    "https://images.unsplash.com/photo-1551288049-bebda4e38f71?w=800&h=200&fit=crop",
    caption="Centro de Reportes",
    use_container_width=True
)

st.divider()

# ── Datos de ejemplo ──────────────────────────────────────────────────────────
@st.cache_data
def cargar_datos_ventas():
    meses = ["Ene", "Feb", "Mar", "Abr", "May", "Jun",
             "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
    np.random.seed(42)
    ventas_2023 = [18.2, 21.5, 19.8, 24.1, 22.7, 28.3,
                   26.5, 30.2, 27.8, 32.4, 35.1, 41.6]
    ventas_2024 = [22.1, 25.3, 23.7, 28.9, 31.2, 33.5,
                   29.8, 35.7, 38.2, 36.9, 40.3, 47.8]
    return pd.DataFrame({
        "Mes": meses,
        "Ventas_2023": ventas_2023,
        "Ventas_2024": ventas_2024
    })

@st.cache_data
def cargar_detalle_ventas():
    fechas = pd.date_range(start="2024-01-01", end="2024-12-31", freq="W")
    np.random.seed(7)
    return pd.DataFrame({
        "Fecha": fechas,
        "Ventas": np.random.randint(800_000, 4_500_000, len(fechas)),
        "Clientes": np.random.randint(12, 85, len(fechas)),
        "Productos_Vendidos": np.random.randint(30, 200, len(fechas)),
        "Región": np.random.choice(["Bogotá", "Medellín", "Cali", "Barranquilla"], len(fechas))
    })

df_ventas  = cargar_datos_ventas()
df_detalle = cargar_detalle_ventas()

# ── Selector de fechas ────────────────────────────────────────────────────────
st.subheader("🗓️ Rango de Análisis")
col_d1, col_d2 = st.columns(2)
with col_d1:
    fecha_inicio = st.date_input(
        "Fecha inicio",
        value=date(2024, 1, 1),
        min_value=date(2024, 1, 1),
        max_value=date(2024, 12, 31)
    )
with col_d2:
    fecha_fin = st.date_input(
        "Fecha fin",
        value=date(2024, 12, 31),
        min_value=date(2024, 1, 1),
        max_value=date(2024, 12, 31)
    )

# Filtrar por rango
df_rango = df_detalle[
    (df_detalle["Fecha"].dt.date >= fecha_inicio) &
    (df_detalle["Fecha"].dt.date <= fecha_fin)
].copy()

dias = (fecha_fin - fecha_inicio).days or 1

st.divider()

# ── KPIs ──────────────────────────────────────────────────────────────────────
st.subheader("📌 Indicadores Clave (KPIs)")

ventas_total    = int(df_rango["Ventas"].sum())
clientes_activos = int(df_rango["Clientes"].sum())
productos_vendidos = int(df_rango["Productos_Vendidos"].sum())

# Deltas respecto al periodo anterior
df_anterior = df_detalle[
    (df_detalle["Fecha"].dt.date >= fecha_inicio - timedelta(days=dias)) &
    (df_detalle["Fecha"].dt.date < fecha_inicio)
]
delta_ventas   = ventas_total - int(df_anterior["Ventas"].sum()) if len(df_anterior) else 0
delta_clientes = clientes_activos - int(df_anterior["Clientes"].sum()) if len(df_anterior) else 0
delta_productos = productos_vendidos - int(df_anterior["Productos_Vendidos"].sum()) if len(df_anterior) else 0

col_k1, col_k2, col_k3 = st.columns(3)
with col_k1:
    st.metric(
        "💰 Ventas Totales",
        f"${ventas_total:,.0f}",
        delta=f"${delta_ventas:+,.0f} vs periodo anterior"
    )
with col_k2:
    st.metric(
        "👥 Clientes Activos",
        f"{clientes_activos:,}",
        delta=f"{delta_clientes:+,} vs periodo anterior"
    )
with col_k3:
    st.metric(
        "📦 Productos Vendidos",
        f"{productos_vendidos:,}",
        delta=f"{delta_productos:+,} vs periodo anterior"
    )

st.divider()

# ── Gráfico de líneas ─────────────────────────────────────────────────────────
st.subheader("📈 Evolución de Ventas Mensuales")

col_g1, col_g2 = st.columns([3, 1])
with col_g2:
    mostrar_2023 = st.checkbox("Mostrar 2023", value=True)
    mostrar_2024 = st.checkbox("Mostrar 2024", value=True)
    mostrar_area  = st.checkbox("Área bajo curva", value=False)

with col_g1:
    fig, ax = plt.subplots(figsize=(10, 4.5))
    x = np.arange(len(df_ventas["Mes"]))

    if mostrar_2023:
        if mostrar_area:
            ax.fill_between(x, df_ventas["Ventas_2023"], alpha=0.15, color="#4C72B0")
        ax.plot(x, df_ventas["Ventas_2023"], marker="o", linewidth=2.2,
                color="#4C72B0", label="2023", markersize=5)

    if mostrar_2024:
        if mostrar_area:
            ax.fill_between(x, df_ventas["Ventas_2024"], alpha=0.15, color="#DD8452")
        ax.plot(x, df_ventas["Ventas_2024"], marker="s", linewidth=2.2,
                color="#DD8452", label="2024", markersize=5)

    ax.set_xticks(x)
    ax.set_xticklabels(df_ventas["Mes"], fontsize=10)
    ax.set_ylabel("Ventas (millones COP)", fontsize=10)
    ax.set_title("Ventas Mensuales 2023 vs 2024", fontsize=13, fontweight="bold")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(fontsize=10)
    ax.grid(axis="y", linestyle="--", alpha=0.4)

    # Anotar máximo 2024
    idx_max = df_ventas["Ventas_2024"].idxmax()
    ax.annotate(
        f"Máx: {df_ventas['Ventas_2024'][idx_max]}M",
        xy=(idx_max, df_ventas["Ventas_2024"][idx_max]),
        xytext=(idx_max - 1.5, df_ventas["Ventas_2024"][idx_max] + 2),
        arrowprops=dict(arrowstyle="->", color="gray"),
        fontsize=9, color="gray"
    )

    st.pyplot(fig)
    plt.close(fig)

st.divider()

# ── Tabla resumen del rango ───────────────────────────────────────────────────
st.subheader("🗃️ Detalle del Periodo Seleccionado")

resumen_region = (
    df_rango.groupby("Región")
    .agg(Ventas=("Ventas", "sum"),
         Clientes=("Clientes", "sum"),
         Productos=("Productos_Vendidos", "sum"))
    .reset_index()
    .sort_values("Ventas", ascending=False)
)
resumen_region["Ventas"] = resumen_region["Ventas"].apply(lambda x: f"${x:,.0f}")

st.dataframe(resumen_region, use_container_width=True)
st.caption(f"Semanas analizadas: {len(df_rango)} | Periodo: {fecha_inicio} → {fecha_fin}")

st.divider()

# ── Descarga de reporte ───────────────────────────────────────────────────────
st.subheader("⬇️ Exportar Reporte")

@st.cache_data
def generar_csv(df):
    return df.to_csv(index=False).encode("utf-8")

col_btn1, col_btn2 = st.columns(2)

with col_btn1:
    csv_detalle = generar_csv(df_rango[["Fecha", "Región", "Ventas", "Clientes", "Productos_Vendidos"]])
    st.download_button(
        label="📥 Descargar detalle semanal (CSV)",
        data=csv_detalle,
        file_name=f"reporte_detalle_{fecha_inicio}_{fecha_fin}.csv",
        mime="text/csv",
        use_container_width=True
    )

with col_btn2:
    csv_resumen = generar_csv(
        df_rango.groupby("Región")
        .agg(Ventas=("Ventas","sum"), Clientes=("Clientes","sum"),
             Productos=("Productos_Vendidos","sum"))
        .reset_index()
    )
    st.download_button(
        label="📥 Descargar resumen por región (CSV)",
        data=csv_resumen,
        file_name=f"reporte_region_{fecha_inicio}_{fecha_fin}.csv",
        mime="text/csv",
        use_container_width=True
    )