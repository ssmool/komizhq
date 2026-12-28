# KABA 0.2 Alpha — retained drawing engine

The engine reconstructs local photographs from chromatic regions. It uses
a weighted central color mode in 20 x 20 windows, a multiscale guided Lab
image, connected region growth, pigment reconstruction, K-means palette,
structural boundaries, and directional microtexture. No GPU or generative
model is required. The implementation is preserved in 0.3.1.

## CLI

```bash
komizhq-brush draw photo.webp drawing.png
komizhq-brush draw photo.webp painting.png --brush-precision 35 --abstraction 93 --palette-size 64 --contour-strength 35 --brush-oiliness 60 --mask oil --mask-strength 25
komizhq-brush draw photo.webp comics.png --brush-precision 42 --abstraction 95 --palette-size 36 --contour-strength 90 --brush-oiliness 12 --sharpness 75 --mask comic --mask-strength 40
```

## API

```python
import komizhq as khq

stats = khq.draw_image(
    "photo.webp", "drawing.png",
    base_range=20, max_range=240,
    brush_precision=45, brush_intensity=100,
    brightness=50, shadows=55, sharpness=60,
    brush_oiliness=40,
    abstraction=88, palette_size=44, contour_strength=75,
)
print(stats.to_dict())
```

Aliases: adaptive_brush, draw_image, cartoonize_image.
adaptive_brush_image(image, ...) supports Pillow Image objects.
Input files are not overwritten.

| Argument | Default | Meaning |
|---|---:|---|
| base_range | 20 | Initial window in actual image pixels |
| max_range | 240 | Expansion limit, configurable to 512 |
| brush_precision | 45 | 100: 20 px, 0: 240 px by default |
| brush_intensity | 100 | Final reconstruction influence; 0 preserves source |
| brightness | 50 | Global brightness; 50 is neutral |
| shadows | 55 | Inner boundary enhancement |
| sharpness | 60 | Outline definition/scale |
| brush_oiliness | 40 | Blending and directional microtexture |
| abstraction | 88 | Simplification and palette strength |
| palette_size | 44 | Target palette centers (2–128) |
| contour_strength | 75 | Structural contour strength |
| seed | 42 | Reproducibility |
| mode | reconstruct | New core; legacy uses 0.1 logic |

Intensity controls range from 0 to 100. Abstraction 0 disables guided
simplification and quantization, not the full engine. For exact identity
use brush_intensity=0. The output may include more distinct colors than
palette_size because palette centers are softly blended. The effective
region may be smaller than the maximum due to connectivity/color boundaries.

Legacy core:

```bash
komizhq-brush draw photo.webp legacy.png --mode legacy --base-range 20 --max-range 100 --brightness 50 --shadows 45 --sharpness 60 --brush-intensity 70 --brush-oiliness 40 --brush-precision 75
```

Masks were updated, so the legacy command without masks uses the old core but
does not guarantee byte-for-byte reproduction of historical files.

## Masks and limitations

Built-ins: oil, watercolor, pencil, ink, pastel, comic. Oil and pencil use
directional stochastic texture, ink structural outlines, and comic a
shadow-weighted halftone. The external crosshatch example restricts hatching
to shadows. See PLUGINS.md.

This is not a generative model or semantic segmentation system. Palette
bands, loss of fine details, and synthetic texture can remain. High-resolution
images require substantial RAM. The engine works in sRGB/CIELAB D65,
8-bit RGB/RGBA without print ICC management, preserving EXIF-oriented
dimensions and alpha.
