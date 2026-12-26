"""Publish a reproducible selection of SVG palettes and matching CSS themes."""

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
EXTRAS = {
    "Split-complementary": (0, 150, 0, 210, 0),
    "Square": (0, 90, 180, 270, 0),
    "Tetradic": (0, 60, 180, 240, 0),
    "Spectrum": (0, 72, 144, 216, 288),
}


def daily_styles(day):
    rng = Random(day.isoformat())
    count = rng.randint(4, 8)
    return [*STYLES, *rng.sample(list(EXTRAS), count - len(STYLES))]


def palette(day, style):
    rng = Random(f"{day}/{style}")
    base = rng.random()
    colors = []
    for i, offset in enumerate((STYLES | EXTRAS)[style]):
        rgb = hls_to_rgb((base + offset / 360) % 1, 0.16 + i * 0.18, rng.uniform(0.48, 0.82))
        colors.append("#" + "".join(f"{round(channel * 255):02X}" for channel in rgb))
    return colors


def luminance(color):
    rgb = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in rgb]
    return sum(v * w for v, w in zip(linear, (0.2126, 0.7152, 0.0722)))


def ink(color):
    return "#000000" if luminance(color) > 0.179 else "#FFFFFF"


def stylesheet(day, style, colors):
    lines = [f"/* {style} | {day} */", f".theme-{style.lower()} {{",
             "  color-scheme: light dark;"]
    for n, color in enumerate(colors, 1):
        lines.append(f"  --swatch-{n}: {color};")
    lines += [
        f"  --surface: light-dark({colors[4]}, {colors[0]});",
        f"  --text: light-dark({ink(colors[4])}, {ink(colors[0])});",
        f"  --accent: {colors[2]};",
        f"  --on-accent: {ink(colors[2])};",
        "  background-color: var(--surface);",
        "  color: var(--text);",
        "}",
    ]
    return "\n".join(lines) + "\n"


def swatch(index, color):
    x = 180 * index
    return (
        f'  <rect x="{x}" width="180" height="144" fill="{color}"/>'
        f'<text x="{x + 90}" y="117" fill="{ink(color)}">{color}</text>'
    )


def render(day, style):
    rows = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 144" '
        'width="900" height="144" font-family="monospace" font-size="21" text-anchor="middle">',
        f'  <title>{style} palette for {day}</title>',
    ]
    for i, color in enumerate(palette(day, style)):
        rows.append(swatch(i, color))
    return "\n".join([*rows, "</svg>", ""])


def write_theme(day, style):
    colors = palette(day, style)
    files = {
        Path("palettes", style.lower() + ".svg"): render(day, style),
        Path("themes", style.lower() + ".css"): stylesheet(day, style, colors),
    }
    changed = []
    for path, content in files.items():
        path.parent.mkdir(exist_ok=True)
        if not path.exists() or path.read_bytes() != content.encode():
            path.write_bytes(content.encode())
            changed.append(path)
    return changed


def publish(day):
    for style in daily_styles(day):
        paths = write_theme(day, style)
        if not paths:
            continue
        accent = palette(day, style)[2]
        message = f"Refresh {style.lower()} theme and swatches with {accent} accent"
        run(["git", "add", "--", *paths], check=True)
        run(["git", "commit", "-m", message, "-m", f"Generated for {day} by Daily palettes.",
             "--", *paths], check=True)


if __name__ == "__main__":
    publish(datetime.now(IST).date())
