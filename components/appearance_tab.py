import base64
from io import BytesIO

import streamlit as st

from services.pass_service import DEMO, render_pass, validate_background
from services.settings import load_settings, save_settings


def _build_candidate(current, uploaded, restore):
    candidate = dict(current)
    if restore:
        candidate["background"] = None
        return candidate, True
    if uploaded is None:
        return candidate, True
    try:
        data = uploaded.getvalue()
        validate_background(data)
    except ValueError as exc:
        st.error(str(exc))
        return candidate, False
    candidate["background"] = base64.b64encode(data).decode("ascii")
    return candidate, True


def render_appearance_tab():
    current = load_settings()

    uploaded = st.file_uploader(
        "Imagen de fondo del pase (PNG de 800 × 1000 píxeles)",
        type=["png"],
        help="Es la imagen que aparece detrás del código QR. Si no estás seguro, consulta antes de cambiarla.",
    )
    restore = st.checkbox(
        "Quitar la imagen y dejar solo el código QR",
        help="Marca esta casilla si quieres volver al pase anterior, sin imagen de fondo.",
    )
    message = st.text_area(
        "Mensaje para los clientes",
        value=current["message"],
        max_chars=1000,
        help="Este texto aparece en la invitación. Escríbelo corto y claro. No reemplaza las notas de cada reserva.",
    )

    candidate, valid = _build_candidate(current, uploaded, restore)
    candidate["message"] = message.strip()

    if valid:
        st.caption("Reserva de ejemplo")
        st.image(BytesIO(base64.b64decode(render_pass(DEMO, candidate))), width=320)

    if st.button("Guardar cambios", disabled=not valid):
        save_settings(
            dict(
                load_settings(),
                background=candidate["background"],
                message=candidate["message"],
            )
        )
        st.success("Pase y mensaje guardados.")
