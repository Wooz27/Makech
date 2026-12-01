import streamlit as st
from components.sidebar import sidebar
from views.render_home import render_home
from views.render_admin import render_admin

#main
def main():
    st.set_page_config(
        page_title="Reservas Makech",
        page_icon="assets/favicon.ico",
        layout="centered",
        initial_sidebar_state="auto",
    )
    #componente del sidebar
    home_page = st.Page(render_home, title="Inicio", icon=":material/home:")
    admin_page = st.Page(render_admin, title="Administración", icon=":material/admin_panel_settings:")

    nav = st.navigation(
        [home_page, admin_page],
        position="hidden",
    )
    
    sidebar(home_page, admin_page)
    
    nav.run()

if __name__ == "__main__":
    main()
