import base64
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from services.qr_service import gen_qr
from services.settings import background_bytes

SIZE = (800, 1000)
PNG_LIMIT = 4 * 1024 * 1024
FONT = Path(__file__).resolve().parents[1] / "assets" / "fonts" / "DejaVuSans.ttf"

DEMO = {
    "name": "María López",
    "area": "terraza",
    "table": ["3"],
    "date": "2026-12-24",
    "time": "20:30",
    "persons": 4,
    "niños": 2,
    "event": "Cumpleaños",
    "nots": "Mesa junto a la ventana",
}


def validate_background(data):
    if len(data) > PNG_LIMIT:
        raise ValueError("El PNG debe pesar máximo 4 MB.")
    try:
        with Image.open(BytesIO(data)) as image:
            if image.format != "PNG" or image.size != SIZE or getattr(image, "n_frames", 1) != 1:
                raise ValueError("Usa un PNG estático de 800 × 1000 px.")
            image.verify()
        with Image.open(BytesIO(data)) as image:
            image.load()
    except (OSError, Image.DecompressionBombError) as exc:
        raise ValueError("No se pudo leer el PNG.") from exc


def render_pass(payload, settings):
    qr = gen_qr(payload)
    background = background_bytes(settings)
    if not background:
        return qr
    with Image.open(BytesIO(background)) as image:
        canvas = image.convert("RGB")
    with Image.open(BytesIO(base64.b64decode(qr))) as source:
        # gen_qr uses qrcode.make's default 10 px/module (border included).
        modules = source.width // 10
        side = modules * (300 // modules)
        symbol = source.convert("RGB").resize((side, side), Image.Resampling.NEAREST)
    draw = ImageDraw.Draw(canvas)
    draw.rectangle((244, 473, 555, 784), fill="white")
    canvas.paste(symbol, (400 - side // 2, 629 - side // 2))
    for y, value, size in (
        (360, payload.get("name"), 39),
        (420, " · ".join(str(payload[k]) for k in ("date", "time") if payload.get(k)), 25),
    ):
        value = " ".join(str(value or "").split())[:200]
        font = ImageFont.truetype(str(FONT), size)
        if draw.textlength(value, font=font) > 650:
            while draw.textlength(value + "…", font=font) > 650:
                value = value[:-1]
            value += "…"
        draw.text((400, y), value, font=font, fill="#F9FBEE", anchor="mm", stroke_width=1, stroke_fill="#263322")
    output = BytesIO()
    canvas.save(output, format="PNG", optimize=True)
    return base64.b64encode(output.getvalue()).decode("ascii")
