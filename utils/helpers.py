import streamlit as st
import pandas as pd
from components.table_views import table_view, table_view_today, table_view_week, load_reservations


def reservations_fragment():
    df = pd.DataFrame(load_reservations())

    selected_view = st.selectbox("Seleccione la vista", ["Todas las reservas", "Reservas de hoy", "Reservas de la semana"])

    if selected_view == "Todas las reservas":
        st.subheader("Todas las reservas")
        table_view(df)
    elif selected_view == "Reservas de hoy":
        st.subheader("Reservas de hoy")
        table_view_today(df)
    elif selected_view == "Reservas de la semana":
        st.subheader("Reservas de la semana")
        table_view_week(df)
    
