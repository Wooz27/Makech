import base64
import streamlit as st
import pandas as pd
from services.n8n_services import N8nService
from services.qr_service import gen_qr


def qr_gallery():
    reservation_service = N8nService()

    st.subheader("QR de reservas")

    with st.spinner("Cargando reservas..."):
        reservations = reservation_service.get_reservations()

    if not reservations:
        st.warning("No hay reservas disponibles o hubo un error al obtenerlas.")
        return

    df = pd.DataFrame(reservations)

    # Filtros
    col1, col2, col3 = st.columns(3)
    with col1:
        search_query = st.text_input("Buscar por nombre", placeholder="Ej: Juan Hernandez")
    with col2:
        areas = ["Todas"] + sorted(df["area"].dropna().unique().tolist()) if "area" in df.columns else ["Todas"]
        area_filter = st.selectbox("Filtrar por área", areas)
    with col3:
        period = st.selectbox("Período", ["Hoy", "Esta semana", "Todas"])

    filtered_df = df.copy()

    # Filtro por período
    if period == "Hoy":
        today = pd.Timestamp.now().strftime("%Y-%m-%d")
        filtered_df = filtered_df[filtered_df["fecha"] == today]
    elif period == "Esta semana":
        temp_df = filtered_df.copy()
        temp_df["fecha"] = pd.to_datetime(temp_df["fecha"], errors="coerce")
        week_number = pd.Timestamp.now().isocalendar().week
        current_year = pd.Timestamp.now().year
        week_mask = (
            (temp_df["fecha"].dt.isocalendar().week == week_number) &
            (temp_df["fecha"].dt.year == current_year)
        )
        filtered_df = filtered_df[week_mask.values]

    if search_query:
        filtered_df = filtered_df[
            filtered_df["nombre"].str.contains(search_query, case=False, na=False)
        ]
    if area_filter != "Todas" and "area" in filtered_df.columns:
        filtered_df = filtered_df[filtered_df["area"].str.lower() == area_filter.lower()]

    if filtered_df.empty:
        st.info("No se encontraron reservas para los filtros seleccionados.")
        return

    st.markdown(f"**{len(filtered_df)} reserva(s) encontrada(s)**")
    st.divider()

    # Galeria: 3 columnas
    cols = st.columns(3)

    for index, (_, row) in enumerate(filtered_df.iterrows()):
        column = cols[index % 3]
        with column:
            customer_name = row.get("nombre", "Sin nombre")
            reservation_date = row.get("fecha", "")
            reservation_time = row.get("hora de entrada", row.get("hora", ""))
            area = row.get("area", "")
            table = row.get("mesa", "")
            adult_count = row.get("adultos", row.get("num_person", ""))
            child_count = row.get("niños", row.get("num_kids", 0))
            event = row.get("eventos", row.get("evento", ""))
            notes = row.get("notas", row.get("comentarios", ""))

            # Regenerar QR desde los datos de la reserva
            qr_base64 = gen_qr({
                "name": customer_name,
                "area": area,
                "table": table,
                "date": reservation_date,
                "time": reservation_time,
                "persons": adult_count,
                "niños": child_count,
                "event": event,
                "nots": notes,
            })

            with st.container(border=True):
                st.markdown(f"**{customer_name}**")
                st.caption(f"📅 {reservation_date}  🕐 {reservation_time}")
                st.caption(f"📍 {area.capitalize() if area else '—'}  🪑 Mesa {table}")

                st.image(
                    f"data:image/png;base64,{qr_base64}",
                    width='stretch',
                )

                image_bytes = base64.b64decode(qr_base64)
                filename = f"qr_{customer_name.replace(' ', '_')}_{reservation_date}.png"
                st.download_button(
                    label="⬇️ Descargar QR",
                    data=image_bytes,
                    file_name=filename,
                    mime="image/png",
                    key=f"dl_qr_{index}",
                    use_container_width=True,
                )
