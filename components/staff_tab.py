import pandas as pd
import streamlit as st

from services.settings import load_settings, save_settings


def render_staff_tab():
    current = load_settings()

    st.caption(
        "Estos nombres aparecen en la lista del menú de la izquierda. "
    )
    df = pd.DataFrame({"Nombre": current.get("staff", [])})
    edited = st.data_editor(
        df,
        num_rows="dynamic",
        hide_index=True,
        width="stretch",
        key="staff_editor",
    )
    names = [str(name).strip() for name in edited["Nombre"].tolist() if str(name).strip()]

    if st.button("Guardar personal"):
        save_settings(dict(load_settings(), staff=names))
        st.success("Lista de personal guardada.")
