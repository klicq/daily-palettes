"""Bundle all changed themes into one edition."""

from generate import daily_styles, generate, palette


def update(day):
    styles = daily_styles(day)
    accent = palette(day, "Tonal")[2]
    return generate(day), f"Publish {len(styles)} CSS themes and SVG previews with {accent} as the tonal accent"
