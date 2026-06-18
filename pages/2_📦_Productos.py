import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

st.set_page_config(page_title="Productos", page_icon="📦", layout="wide")
st.title("📦 Catálogo de Productos")

# Navegación
col1, col2, col3 = st.columns(3)
with col1:
    if st.button("📋 Catálogo", use_container_width=True):
        st.session_state.menu = "catalogo"
with col2:
    if st.button("➕ Nuevo Producto", use_container_width=True):
        st.session_state.menu = "nuevo"
with col3:
    if st.button("📊 Estadísticas", use_container_width=True):
        st.session_state.menu = "estadisticas"

st.divider()

# Imagen de encabezado
st.image(
    "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=800&h=200&fit=crop",
    caption="Catálogo de Productos",
    use_container_width=True
)

# Datos
@st.cache_data
def cargar_productos():
    return pd.DataFrame({
        "ID": [1, 2, 3, 4, 5, 6, 7],
        "Nombre": ["Laptop Pro 15", "Mouse Inalámbrico", "Teclado Mecánico", 
                   "Monitor 27\"", "Webcam HD", "Auriculares BT", "Silla Ergonómica"],
        "Categoría": ["Computadores", "Periféricos", "Periféricos", 
                      "Monitores", "Periféricos", "Audio", "Mobiliario"],
        "Precio": [3200000, 85000, 220000, 980000, 175000, 310000, 850000],
        "Stock": [15, 42, 28, 10, 33, 19, 7]
    })

df = cargar_productos()

menu_actual = st.session_state.get("menu", "catalogo")

# ── CATÁLOGO ──────────────────────────────────────────────────────────────────
if menu_actual == "catalogo":
    st.subheader("📋 Listado de Productos")

    col_f1, col_f2 = st.columns(2)
    with col_f1:
        cat_filter = st.multiselect(
            "Filtrar por categoría",
            options=df["Categoría"].unique()
        )
    with col_f2:
        precio_max = st.slider(
            "Precio máximo (COP)",
            int(df["Precio"].min()),
            int(df["Precio"].max()),
            int(df["Precio"].max())
        )

    df_filtrado = df.copy()
    if cat_filter:
        df_filtrado = df_filtrado[df_filtrado["Categoría"].isin(cat_filter)]
    df_filtrado = df_filtrado[df_filtrado["Precio"] <= precio_max]

    # Formatear precios para visualización
    df_display = df_filtrado.copy()
    df_display["Precio"] = df_display["Precio"].apply(lambda x: f"${x:,.0f}")

    st.dataframe(df_display, use_container_width=True)
    st.caption(f"Mostrando {len(df_filtrado)} de {len(df)} productos")

# ── NUEVO PRODUCTO ─────────────────────────────────────────────────────────────
elif menu_actual == "nuevo":
    st.subheader("➕ Registrar Nuevo Producto")

    with st.form("form_producto"):
        nombre = st.text_input("Nombre del producto")
        categoria = st.selectbox(
            "Categoría",
            ["Computadores", "Periféricos", "Monitores", "Audio", "Mobiliario"]
        )
        precio = st.number_input("Precio (COP)", min_value=0, step=1000)
        stock = st.number_input("Stock inicial", min_value=0, step=1)
        enviado = st.form_submit_button("Guardar Producto")

        if enviado:
            if nombre.strip():
                st.success(f"✅ Producto **{nombre}** registrado correctamente en la categoría *{categoria}*")
            else:
                st.error("⚠️ Por favor ingresa el nombre del producto.")

# ── ESTADÍSTICAS ───────────────────────────────────────────────────────────────
elif menu_actual == "estadisticas":
    st.subheader("📊 Estadísticas de Productos")

    tipo_grafico = st.radio(
        "Selecciona gráfico:",
        ["Precio por Producto", "Stock por Categoría"],
        horizontal=True
    )

    fig, ax = plt.subplots(figsize=(9, 5))

    if tipo_grafico == "Precio por Producto":
        colores = plt.cm.Blues(np.linspace(0.4, 0.85, len(df)))
        bars = ax.bar(df["Nombre"], df["Precio"], color=colores)
        ax.set_title("Precio por Producto (COP)", fontsize=14)
        ax.set_ylabel("Precio (COP)")
        ax.set_xticklabels(df["Nombre"], rotation=30, ha="right", fontsize=9)
        for bar, val in zip(bars, df["Precio"]):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + 30000,
                f"${val/1_000_000:.1f}M" if val >= 1_000_000 else f"${val:,.0f}",
                ha="center", fontsize=8
            )
    else:
        stock_cat = df.groupby("Categoría")["Stock"].sum().sort_values(ascending=True)
        stock_cat.plot(kind="barh", color="steelblue", ax=ax)
        ax.set_title("Stock Total por Categoría", fontsize=14)
        ax.set_xlabel("Unidades en Stock")
        for i, v in enumerate(stock_cat):
            ax.text(v + 0.5, i, str(v), va="center", fontsize=10)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    st.pyplot(fig)
    plt.close(fig)

    # Métricas
    col_m1, col_m2, col_m3, col_m4 = st.columns(4)
    with col_m1:
        st.metric("Total Productos", len(df))
    with col_m2:
        st.metric("Categorías", df["Categoría"].nunique())
    with col_m3:
        st.metric("Precio Promedio", f"${df['Precio'].mean():,.0f}")
    with col_m4:
        st.metric("Stock Total", int(df["Stock"].sum()))