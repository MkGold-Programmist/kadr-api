"""Рисует обложки для готовых фильмов, чтобы карточки в макете не были пустыми.

Обложки абстрактные и лежат в uploads/seed. Свои картинки загружай через POST /upload.
"""

import random

from .config import UPLOAD_DIR

PALETTES = {
    "Драма": ("#2A2320", "#E9C9A8", "#FF6B45"),
    "Фантастика": ("#1B2430", "#C4CED8", "#FF6B45"),
    "Комедия": ("#3A2A1E", "#FF6B45", "#F2EFE9"),
    "Триллер": ("#17181D", "#A3A8B2", "#E9C9A8"),
}


def poster_url(number: int, title: str, category: str) -> str:
    folder = UPLOAD_DIR / "seed"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"movie-{number:02}.svg"
    if not path.exists():
        path.write_text(_draw(title, category), encoding="utf-8")
    return f"/uploads/seed/{path.name}"


def _draw(title: str, category: str) -> str:
    rnd = random.Random(title)  # у одного названия всегда одна и та же обложка
    dark, light, accent = PALETTES[category]
    sun_x, sun_y, sun_r = rnd.randint(330, 570), rnd.randint(230, 380), rnd.randint(90, 170)
    parts = [
        f'<rect width="900" height="900" fill="{dark}"/>',
        f'<circle cx="{sun_x}" cy="{sun_y}" r="{sun_r + 90}" fill="{light}" opacity=".1"/>',
        f'<circle cx="{sun_x}" cy="{sun_y}" r="{sun_r}" fill="{accent}"/>',
    ]
    if category == "Фантастика":
        tilt = rnd.randint(-30, 30)
        parts.append(
            f'<ellipse cx="{sun_x}" cy="{sun_y}" rx="{sun_r * 1.9:.0f}" ry="{sun_r * 0.4:.0f}" fill="none" '
            f'stroke="{light}" stroke-width="8" transform="rotate({tilt} {sun_x} {sun_y})"/>'
        )
    if category == "Триллер":
        for x in range(0, 900, 90):
            top = rnd.randint(330, 560)
            parts.append(f'<rect x="{x}" y="{top}" width="82" height="{900 - top}" fill="{light}" opacity=".28"/>')
    for layer in range(4):  # холмы от дальних к ближним
        base = 520 + layer * 95
        points = " ".join(
            f"{x},{base + rnd.randint(-70, 70)}" for x in range(0, 1050, 150)
        )
        parts.append(
            f'<polygon points="0,900 {points} 900,900" fill="{light if layer % 2 == 0 else dark}" '
            f'opacity="{0.25 + layer * 0.18:.2f}"/>'
        )
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 900" width="900" height="900">{"".join(parts)}</svg>\n'
