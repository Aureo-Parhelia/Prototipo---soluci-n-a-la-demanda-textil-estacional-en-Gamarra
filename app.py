import os
import sys

CARPETA_ACTUAL = os.path.dirname(os.path.abspath(__file__))
if CARPETA_ACTUAL not in sys.path:
    sys.path.insert(0, CARPETA_ACTUAL)

import pandas as pd
import plotly.express as px
import streamlit as st
from generador_datos import generar_dataset_gamarra

st.set_page_config(
    page_title="Gamarra DataLab | ODS 8",
    page_icon="📊",
    layout="wide",
)

st.markdown(
    """
    <style>
        .block-container { padding-top: 1.5rem; padding-bottom: 1.5rem; }
        div[data-testid="stMetric"] {
            background-color: #f8fafc;
            border: 1px solid #e2e8f0;
            padding: 14px 18px;
            border-radius: 10px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


def clasificar_accion(row: pd.Series) -> str:
    if row["ratio_demanda_stock"] >= 1.05 and row["margen_unit_pen"] >= 15.0:
        return "Priorizar lote"
    if row["ratio_demanda_stock"] < 0.85:
        return "Reducir lote"
    return "Mantener base"


@st.cache_data
def cargar_datos() -> pd.DataFrame:
    ruta_csv = os.path.join(CARPETA_ACTUAL, "gamarra_demanda_estacional.csv")
    if not os.path.exists(ruta_csv):
        generar_dataset_gamarra(ruta_csv)

    df = pd.read_csv(ruta_csv).sort_values(["prenda", "mes_num"]).reset_index(drop=True)
    df["margen_unit_pen"] = (df["precio_unit_pen"] - df["costo_unit_pen"]).round(2)
    df["utilidad_bruta_pen"] = (df["unidades_vendidas"] * df["margen_unit_pen"]).round(2)

    media_movil_2m = df.groupby("prenda")["unidades_vendidas"].transform(
        lambda s: s.rolling(2, min_periods=1).mean()
    )
    df["demanda_proyectada_und"] = (
        0.6 * df["unidades_vendidas"] + 0.4 * media_movil_2m
    ).round(0).astype(int)
    df["ratio_demanda_stock"] = (
        df["demanda_proyectada_und"] / df["stock_disponible"]
    ).round(2)
    df["accion_recomendada"] = df.apply(clasificar_accion, axis=1)
    return df


df_total = cargar_datos()

st.sidebar.header("Filtros de Análisis")
prendas_disp = sorted(df_total["prenda"].unique())
prendas_sel = st.sidebar.multiselect(
    "Líneas de prenda",
    options=prendas_disp,
    default=prendas_disp,
)
st.sidebar.caption("Curso: ISC Python: Programación y Análisis de Datos | ODS 8")

df = df_total[df_total["prenda"].isin(prendas_sel)].copy()

if df.empty:
    st.warning("Selecciona al menos una línea de prenda en el panel izquierdo.")
    st.stop()

st.title("Demanda Textil Estacional en Gamarra: Análisis en Python para el ODS 8")
st.caption(
    "Prototipo analítico en Python para apoyar decisiones de producción en MYPES textiles | Jhair Laureano (U20251G534)"
)

pct_priorizar = round((df["accion_recomendada"] == "Priorizar lote").mean() * 100, 1)
pct_ajustar_o_reducir = round(
    (df["accion_recomendada"] != "Priorizar lote").mean() * 100, 1
)
utilidad_total = df["utilidad_bruta_pen"].sum()
unidades_totales = int(df["unidades_vendidas"].sum())

c1, c2, c3, c4 = st.columns(4)
c1.metric("Demanda Analizada", f"{unidades_totales:,} und.")
c2.metric("Utilidad Bruta Estimada", f"S/ {utilidad_total:,.0f}")
c3.metric("Escenarios: Priorizar Lote", f"{pct_priorizar}%")
c4.metric("Escenarios: Mantener / Reducir", f"{pct_ajustar_o_reducir}%")

st.divider()

col_izq, col_der = st.columns([1.35, 1])

with col_izq:
    st.subheader("1. Curva Estacional de Demanda por Prenda")
    fig_linea = px.line(
        df.sort_values("mes_num"),
        x="mes",
        y="unidades_vendidas",
        color="prenda",
        markers=True,
        labels={
            "mes": "Mes",
            "unidades_vendidas": "Unidades vendidas",
            "prenda": "Línea de prenda",
        },
        template="plotly_white",
    )
    fig_linea.update_layout(
        height=390,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        margin=dict(l=20, r=20, t=30, b=20),
    )
    st.plotly_chart(fig_linea, use_container_width=True)

with col_der:
    st.subheader("2. Utilidad Bruta por Campaña (S/)")
    resumen_campana = (
        df.groupby("campana", as_index=False)["utilidad_bruta_pen"]
        .sum()
        .sort_values("utilidad_bruta_pen", ascending=True)
    )
    fig_bar = px.bar(
        resumen_campana,
        x="utilidad_bruta_pen",
        y="campana",
        orientation="h",
        text_auto=".3s",
        labels={
            "utilidad_bruta_pen": "Utilidad bruta (S/)",
            "campana": "Campaña comercial",
        },
        template="plotly_white",
    )
    fig_bar.update_traces(marker_color="#1e3a8a", textposition="outside")
    fig_bar.update_layout(
        height=390,
        margin=dict(l=20, r=40, t=30, b=20),
    )
    st.plotly_chart(fig_bar, use_container_width=True)

st.subheader("3. Señales Operativas de Producción (Muestra Prioritaria)")
tabla_vista = (
    df[
        [
            "mes",
            "campana",
            "prenda",
            "unidades_vendidas",
            "stock_disponible",
            "demanda_proyectada_und",
            "ratio_demanda_stock",
            "margen_unit_pen",
            "accion_recomendada",
        ]
    ]
    .sort_values("ratio_demanda_stock", ascending=False)
    .head(10)
)
st.dataframe(tabla_vista, use_container_width=True, hide_index=True)