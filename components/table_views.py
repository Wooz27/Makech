import streamlit as st  
from services.n8n_services import N8nService
import pandas as pd

reservation_service = N8nService()

compact_columns = ["fecha", "nombre", "area", "mesa", "hora de entrada",
                   "eventos","adultos","niños","numero","mail","notas", "notas cliente"]

# Nombres legibles para los encabezados de la tabla
COLUMN_CONFIG = {
    "fecha":          st.column_config.TextColumn("Fecha"),
    "nombre":         st.column_config.TextColumn("Nombre"),
    "area":           st.column_config.TextColumn("Área"),
    "mesa":           st.column_config.TextColumn("Mesa"),
    "hora de entrada":st.column_config.TextColumn("Hora"),
    "eventos":        st.column_config.TextColumn("Evento"),
    "adultos":        st.column_config.NumberColumn("Adultos"),
    "niños":          st.column_config.NumberColumn("Niños"),
    "numero":         st.column_config.TextColumn("Teléfono"),
    "mail":           st.column_config.TextColumn("Correo"),
    "notas":          st.column_config.TextColumn("Notas"),
    "notas cliente": st.column_config.TextColumn("Notas del cliente")
}

def load_reservations():
    return reservation_service.get_reservations()

def table_view(df=None):
    if df is None:
        df = pd.DataFrame(load_reservations())
    if not df.empty:
        filtered_df = df[compact_columns]
        st.dataframe(filtered_df, hide_index=True, width='stretch', column_config=COLUMN_CONFIG)
    
    elif df.empty:
        st.warning("No hay reservas disponibles o hubo un error al obtenerlas.")

def table_view_today(df=None):
    if df is None:
        df = pd.DataFrame(load_reservations())
    if not df.empty:
        today_df = df[df["fecha"] == pd.Timestamp.now().strftime("%Y-%m-%d")]
        filtered_df = today_df[compact_columns]
        if filtered_df.empty:
            st.warning("No hay reservas para hoy.")
        else:
            st.dataframe(filtered_df, hide_index=True, width='stretch', column_config=COLUMN_CONFIG)

    else:
        st.warning("No hay reservas disponibles o hubo un error al obtenerlas.")

def table_view_week(df=None):
    if df is None:
        df = pd.DataFrame(load_reservations())
    if not df.empty:
        reservations_df = df.copy()
        reservations_df["fecha"]= pd.to_datetime(reservations_df["fecha"], errors="coerce")
        week_number = pd.Timestamp.now().isocalendar().week
        current_year = pd.Timestamp.now().year

        weekly_df = reservations_df[(reservations_df["fecha"].dt.isocalendar().week == week_number) &
                       (reservations_df["fecha"].dt.year == current_year)
                       ]
        
        filtered_df = weekly_df[compact_columns].copy()
        filtered_df["fecha"] = filtered_df["fecha"].dt.strftime("%Y-%m-%d")
        if filtered_df.empty:
            st.warning("No hay reservas para esta semana.")
        else:
            st.dataframe(filtered_df, hide_index=True, width='stretch', column_config=COLUMN_CONFIG)
    else:
        st.warning("No hay reservas disponibles o hubo un error al obtenerlas.")