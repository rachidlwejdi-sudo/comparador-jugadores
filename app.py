import streamlit as st
import matplotlib.pyplot as plt
from mplsoccer import Radar
st.set_page_config(page_title="Comparador de jugadores", layout="wide")

st.title("Comparador de jugadores")
st.caption("Datos de FBref, temporada 2024-2025. Los valores son percentiles por 90 minutos respecto a los jugadores de la competición elegida (con los minutos mínimos indicados).")
import pandas as pd

@st.cache_data
def cargar_datos():
    return pd.read_csv("DATA/BBDD_FBREF_2024_2025.csv")

df = cargar_datos()
st.sidebar.header("Filtros")

ligas = sorted(df["Competition"].dropna().unique())
liga = st.sidebar.selectbox("Competición", ligas)

min_minutos = st.sidebar.slider("Minutos mínimos", 0, 3000, 900, step=100)

df_filtrado = df[(df["Competition"] == liga) & (df["Minutes_Played"] >= min_minutos)]

jugadores = sorted(df_filtrado["Player"].dropna().unique())

col1, col2 = st.columns(2)
jugador_a = col1.selectbox("Jugador A", jugadores, index=0)
jugador_b = col2.selectbox("Jugador B", jugadores, index=1)

st.write(f"Comparando a {jugador_a} con {jugador_b}")
opciones = [
    "Goals", "Expected_Goals", "Expected_Assists", "Shots",
    "Key_Passes", "Progressive_Passes", "Progressive_Carries",
    "Shot_Creating_Actions", "TakeOns_Successful",
    "Tackles_And_Interceptions", "Recoveries", "Aerial_Duels_Won",
]

metricas = st.sidebar.multiselect("Métricas del radar", opciones, default=opciones[:6])

if len(metricas) < 3:
    st.warning("Elige al menos 3 métricas para poder dibujar el radar.")
    st.stop()

df_p90 = df_filtrado.copy()
df_p90[metricas] = df_p90[metricas].div(df_p90["Minutes_Played"] / 90, axis=0)

percentiles = df_p90[metricas].rank(pct=True) * 100
percentiles["Player"] = df_p90["Player"]

valores_a = percentiles[percentiles["Player"] == jugador_a][metricas].iloc[0].round(0).tolist()
valores_b = percentiles[percentiles["Player"] == jugador_b][metricas].iloc[0].round(0).tolist()

etiquetas = [m.replace("_", " ") for m in metricas]

radar = Radar(
    params=etiquetas,
    min_range=[0] * len(metricas),
    max_range=[100] * len(metricas),
)

fig, ax = radar.setup_axis()
radar.draw_circles(ax=ax, facecolor="#f2f2f2", edgecolor="#cccccc")
radar.draw_radar_compare(
    valores_a, valores_b, ax=ax,
    kwargs_radar={"facecolor": "#1f77b4", "alpha": 0.6},
    kwargs_compare={"facecolor": "#d62728", "alpha": 0.6},
)
radar.draw_range_labels(ax=ax, fontsize=10)
radar.draw_param_labels(ax=ax, fontsize=12)

st.pyplot(fig)
st.markdown(f":blue[**{jugador_a}**] vs :red[**{jugador_b}**]")
