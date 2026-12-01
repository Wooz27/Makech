import pandas as pd
import streamlit as st

from services.settings import load_settings, save_settings


def _clean_areas(edited):
    areas = {}
    for _, row in edited.iterrows():
        name = str(row["Área"]).strip()
        if not name:
            continue
        try:
            count = max(1, int(row["Cantidad de mesas"]))
        except (TypeError, ValueError):
            count = 1
        areas[name] = count
    return areas


def render_areas_tab():
    current = load_settings()

    st.caption(
        "Cuántas mesas hay en cada área?"
        
    )
    areas = current.get("areas", {})
    df = pd.DataFrame({"Área": list(areas.keys()), "Cantidad de mesas": list(areas.values())})
    edited = st.data_editor(
        df,
        num_rows="dynamic",
        hide_index=True,
        width="stretch",
        key="areas_editor",
    )

    if st.button("Guardar mesas"):
        save_settings(dict(load_settings(), areas=_clean_areas(edited)))
        st.success("Cantidad de mesas guardada.")
