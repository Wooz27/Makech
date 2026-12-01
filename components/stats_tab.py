import altair as alt
import pandas as pd
import streamlit as st
from streamlit_extras.metric_cards import style_metric_cards

from services.n8n_services import N8nService

BRAND = "#2E7D32"


def _is_dark_theme():
    try:
        theme = st.context.theme
    except Exception:
        return False
    if theme is None:
        return False
    theme_type = theme.get("type") if hasattr(theme, "get") else getattr(theme, "type", None)
    return theme_type == "dark"


def _counts_data(series, axis_label, top_n):
    if not top_n:
        counts = series.fillna("Sin dato").astype(str).value_counts()
        return counts.rename_axis(axis_label).reset_index(name="Reservas"), []

    clean = series.astype("string").str.strip()
    is_blank = clean.isna() | (clean == "")
    blank_count = int(is_blank.sum())
    counts = clean[~is_blank].value_counts()

    grouped = []
    others_total = blank_count
    if counts.size > top_n:
        head = counts.iloc[:top_n].copy()
        tail = counts.iloc[top_n:]
        grouped = list(tail.items())
        others_total += int(tail.sum())
    else:
        head = counts.copy()

    if blank_count:
        grouped.append(("Sin evento", blank_count))
    if others_total:
        head.loc["Otros eventos"] = others_total

    return head.rename_axis(axis_label).reset_index(name="Reservas"), grouped


def _bar_chart(series, axis_label, horizontal=False, top_n=None, height=300):
    data, grouped = _counts_data(series, axis_label, top_n)
    label_color = "#FFFFFF" if _is_dark_theme() else "#1B1B1B"

    if horizontal:
        base = alt.Chart(data).encode(
            y=alt.Y(f"{axis_label}:N", sort="-x", axis=alt.Axis(labelAngle=0, title=axis_label)),
            x=alt.X(
                "Reservas:Q",
                scale=alt.Scale(domainMin=0),
                axis=alt.Axis(format="d", tickMinStep=1, title="Reservas"),
            ),
        )
        bars = base.mark_bar(cornerRadiusTopRight=4, cornerRadiusBottomRight=4, color=BRAND)
        labels = base.mark_text(align="left", dx=4, fontWeight="bold", color=label_color).encode(
            text=alt.Text("Reservas:Q", format="d")
        )
    else:
        base = alt.Chart(data).encode(
            x=alt.X(f"{axis_label}:N", sort="-y", axis=alt.Axis(labelAngle=0, title=axis_label)),
            y=alt.Y(
                "Reservas:Q",
                scale=alt.Scale(domainMin=0),
                axis=alt.Axis(format="d", tickMinStep=1, title="Reservas"),
            ),
        )
        bars = base.mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4, color=BRAND)
        labels = base.mark_text(dy=-8, fontWeight="bold", color=label_color).encode(
            text=alt.Text("Reservas:Q", format="d")
        )

    st.altair_chart((bars + labels).properties(height=height), width="stretch")
    return grouped


def _pick_column(df, *names):
    for name in names:
        if name in df.columns:
            return name
    return None


def _sum_column(df, column):
    if column is None:
        return 0
    return int(pd.to_numeric(df[column], errors="coerce").fillna(0).sum())


def _most_common(series):
    series = series.dropna()
    if series.empty:
        return None, 0
    counts = series.value_counts()
    return counts.idxmax(), int(counts.max())


def _party_sizes(df, adults_col, kids_col):
    adults = pd.to_numeric(df[adults_col], errors="coerce").fillna(0) if adults_col else 0
    kids = pd.to_numeric(df[kids_col], errors="coerce").fillna(0) if kids_col else 0
    return (adults + kids).astype(int)


def _average_per_day(df):
    if "fecha" not in df.columns:
        return float(len(df))
    days = pd.to_datetime(df["fecha"], errors="coerce").dt.date.nunique()
    return len(df) / days if days else float(len(df))


def render_stats_tab():
    reservations = N8nService().get_reservations()
    if not reservations:
        st.warning("Todavía no hay reservas para mostrar estadísticas.")
        return

    df = pd.DataFrame(reservations)
    today = pd.Timestamp.now().strftime("%Y-%m-%d")

    adults_col = _pick_column(df, "adultos", "num_person")
    kids_col = _pick_column(df, "niños", "num_kids")
    event_col = _pick_column(df, "eventos", "evento")

    size, size_count = _most_common(_party_sizes(df, adults_col, kids_col))
    common_event, event_count = _most_common(df[event_col]) if event_col else (None, 0)

    st.subheader("Resumen")
    st.caption("Incluye todas las reservas registradas.")

    first = st.columns(2)
    first[0].metric("Reservas totales", len(df))
    first[1].metric("Promedio de reservas", f"{_average_per_day(df):.1f} por día")

    second = st.columns(2)
    second[0].metric(
        "Frecuencia máxima",
        f"{size} personas" if size is not None else "—",
        help=f"El grupo que más se repite {size_count} veces." if size is not None else None,
    )
    second[1].metric(
        "Evento con más reservas",
        common_event if common_event is not None else "—",
        help=f"Se repite {event_count} veces." if common_event is not None else None,
    )

    third = st.columns(3)
    third[0].metric("Reservas de hoy", int((df["fecha"] == today).sum()) if "fecha" in df.columns else 0)
    third[1].metric("Adultos", _sum_column(df, adults_col))
    third[2].metric("Niños", _sum_column(df, kids_col))

    style_metric_cards(
        background_color="#1E1E1E" if _is_dark_theme() else "#FFFFFF",
        border_color="#3A3A3A" if _is_dark_theme() else "#E6E6E6",
        border_left_color=BRAND,
        border_radius_px=10,
    )

    st.divider()

    if "area" in df.columns:
        st.subheader("Reservas por área")
        _bar_chart(df["area"], "Área")

    if event_col:
        st.subheader("Reservas por tipo de evento")
        st.caption("Se muestran los 8 eventos más frecuentes; el resto se agrupa en Otros eventos.")
        grouped = _bar_chart(df[event_col], "Evento", horizontal=True, top_n=8, height=320)
        if grouped:
            with st.expander(f"Qué incluye Otros eventos ({len(grouped)} tipos)"):
                for name, count in grouped:
                    st.write(f"{name}: {count}")
