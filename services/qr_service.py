import qrcode
import base64
from io import BytesIO


def gen_qr(payload):
    name = payload.get("name")
    area = payload.get("area")
    table = payload.get("table")
    date = payload.get("date")
    time = payload.get("time")
    adult_count = payload.get("persons")
    event = payload.get("event")
    notes = payload.get("nots")
    child_count = payload.get("niños")

    qr = qrcode.make(f"""
    Nombre: {name}
    Área: {area}
    Mesa: {table}
    Fecha: {date}
    Hora: {time}
    Adultos: {adult_count}
    Niños: {child_count}
    Evento: {event}
    Notas: {notes}
""")
    buffer = BytesIO()
    qr.save(buffer, format="PNG")
    return base64.b64encode(buffer.getvalue()).decode("utf-8")


