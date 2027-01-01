# Daily palettes

Each edition includes 4–8 color studies and matching CSS. Each swatch shows its hex code.
Browse [past editions](https://github.com/klicq/daily-palettes/commits/main/palettes/) in the commit history.

### Tonal

![Tonal palette](palettes/tonal.svg)

### Analogous

![Analogous palette](palettes/analogous.svg)

### Complementary

![Complementary palette](palettes/complementary.svg)

### Triadic

![Triadic palette](palettes/triadic.svg)

## Use a theme

Copy a file from [themes](themes/) and add its class to a container.
The background and text adapt to the system color scheme.

```html
<link rel="stylesheet" href="themes/tonal.css">
<section class="theme-tonal">
  <button style="background:var(--accent);color:var(--on-accent)">Save</button>
</section>
```

Each theme also exposes `--swatch-1` through `--swatch-5`. The four palettes above
refresh together. Split-complementary, square, tetradic and spectrum rotate in a
random subset. Each file keeps its most recent edition and includes the date.

## Schedule

The [workflow](.github/workflows/daily.yml) participates in a rotation across ten projects.
On selected days it tests and publishes the complete edition in a single automated
commit. The date determines which styles appear and seeds their colors.
Run `python generate.py` to write today's files locally without committing.

To run it manually or pause it, open [Daily palettes in Actions](https://github.com/klicq/daily-palettes/actions/workflows/daily.yml).
