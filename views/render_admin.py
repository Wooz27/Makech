import streamlit as st

from components.areas_tab import render_areas_tab
from components.appearance_tab import render_appearance_tab
from components.staff_tab import render_staff_tab
from components.stats_tab import render_stats_tab
from services.auth_service import login


def render_admin():
    if not st.session_state.get("admin_authenticated"):
        _login_screen()
        return

    st.title("Panel administrativo")
    if st.button("Cerrar sesión"):
        st.session_state["admin_authenticated"] = False
        st.rerun()

    appearance, staff, areas, stats = st.tabs(
        ["Pase y mensaje", "Personal", "Mesas", "Estadísticas"]
    )
    with appearance:
        render_appearance_tab()
    with staff:
        render_staff_tab()
    with areas:
        render_areas_tab()
    with stats:
        render_stats_tab()


def _login_screen():
    st.title("Panel administrativo")
    with st.form("admin_login", clear_on_submit=True):
        password = st.text_input("Contraseña", type="password")
        if st.form_submit_button("Entrar", width="stretch"):
            try:
                authenticated = login(password)
            except ValueError as error:
                st.error(str(error))
                return
            if authenticated:
                st.session_state["admin_authenticated"] = True
                st.rerun()
            else:
                st.error("Contraseña incorrecta. Inténtalo de nuevo.")
