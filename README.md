# Daily palettes

GitHub Actions generates 4–8 color studies each day. Each swatch shows its hex code.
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
refresh daily. Split-complementary, square, tetradic and spectrum rotate in a
random subset. Each file keeps its most recent edition and includes the date.

## Schedule

The [workflow](.github/workflows/daily.yml) runs at 09:47 India time and checks again
at 17:47 in case the first run was missed. The date seeds the selection and colors,
so a second run on the same day skips completed themes. Each generated commit
pairs a palette with its CSS and names its accent color. A single push publishes the batch.

To run it manually or pause it, open [Daily palettes in Actions](https://github.com/klicq/daily-palettes/actions/workflows/daily.yml).
