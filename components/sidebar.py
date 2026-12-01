import streamlit as st
from components.evo_conect import is_whatsapp_connected
from services.settings import load_settings

def sidebar(home_page, admin_page):
    st.sidebar.title("Hola, quien esta trabajando? 👋")
    with st.sidebar.expander("Personal"):
        selected_staff_member = st.radio("Selecciona tu usuario", options=load_settings().get("staff") or ["Otro"], key = "personal_selection")
        st.markdown("## Recuerda que tienes que seleccionar tu usuario para que las reservas se asignen correctamente")

    st.sidebar.page_link(home_page, label="Inicio")
    st.sidebar.page_link(admin_page, label="Administración")

    if is_whatsapp_connected():
        st.sidebar.success("WhatsApp conectado")
    else:
        st.sidebar.warning("Falta conectar a whatsapp")


    