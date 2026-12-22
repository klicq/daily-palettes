"""Publish four deterministic palettes per day, retaining past editions in Git."""

from colorsys import hls_to_rgb
from datetime import datetime, timedelta, timezone
from pathlib import Path
from random import Random
from subprocess import run


IST = timezone(timedelta(hours=5, minutes=30))
STYLES = {
    "Tonal": (0, 0, 0, 0, 0),
    "Analogous": (-60, -30, 0, 30, 60),
    "Complementary": (0, 0, 180, 180, 0),
    "Triadic": (0, 120, 240, 120, 0),
}


def swatch(index, hue, saturation, lightness):
    rgb = hls_to_rgb(hue % 1, lightness, saturation)
    color = "#" + "".join(f"{round(channel * 255):02X}" for channel in rgb)
    linear = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in rgb]
    luminance = sum(v * w for v, w in zip(linear, (0.2126, 0.7152, 0.0722)))
    ink = "#000" if luminance > 0.179 else "#FFF"
    x = 180 * index
    return (
        f'  <rect x="{x}" width="180" height="144" fill="{color}"/>'
        f'<text x="{x + 90}" y="117" fill="{ink}">{color}</text>'
    )


def render(day, style):
    rng = Random(f"{day}/{style}")
    base = rng.random()
    rows = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 144" '
        'width="900" height="144" font-family="monospace" font-size="21" text-anchor="middle">',
        f'  <title>{style} palette for {day}</title>',
    ]
    for i, offset in enumerate(STYLES[style]):
        rows.append(swatch(i, base + offset / 360, rng.uniform(0.48, 0.82), 0.16 + i * 0.18))
    return "\n".join([*rows, "</svg>", ""])


def main():
    day = datetime.now(IST).date()
    folder = Path("palettes")
    folder.mkdir(exist_ok=True)
    for style in STYLES:
        path = folder / f"{style.lower()}.svg"
        content = render(day, style).encode()
        if path.exists() and path.read_bytes() == content:
            continue
        path.write_bytes(content)
        run(["git", "add", "--", path], check=True)
        run(["git", "commit", "-m", f"Generate {style.lower()} palette for {day}",
             "--", path], check=True)


if __name__ == "__main__":
    main()
