# KABA 0.2 specification — pictorial reconstruction

## Diagnosis of the old version

The 0.1 core started from the Lab photograph, retained a large portion of
the original color per region, kept the photo in uncovered pixels, returned
a global blend with the original, and used periodic textures. Regional pixel
coverage did not measure artistic quality. The default maximum range was
100; precision 70 yielded a 44 px limit. Increasing that limit alone would
not remove photographic detail.

## Version 2 method

1. Load the oriented RGB/RGBA photo. Convert to CIELAB D65.
2. Calculate a multiscale pictorial guide using a per-channel guided filter.
   For each channel P, local mean m, variance v, A=v/(v+epsilon),
   B=m-A*m; output mean(A)*P+mean(B). Three passes at radii
   round(.055R), round(.12R), round(.055R), minimum 1. Local means are
   normalized by valid pixels when alpha is present.
3. R = round(B + (M-B)*(1-P/100)). B=20, M=240, P=precision.
   T=10+34*(1-P/100), Delta E 76 threshold. Stride
   max(1,floor(.65B),min(2B,floor(.26R))). A larger stride permits
   larger windows without excessive quadratic cost.
4. In each initial window of the ORIGINAL photo, compute the chromatic
   mode in Lab bins (8/12/12), weighted by a central Gaussian.
   The representative color is an actual source pixel; keep location/HEX.
5. Grow a 4-connected region in the smoothed guide from the
   representative location. Admit only pixels within the Delta E 76 threshold.
6. Pigment = .82*Lab_guide_center + .18*Lab_original_representative.
   Interpolate with the local guide to create chromatic masses. Overlap
   regions with Gaussian weights; uncovered pixels use the reconstructed
   guide rather than the raw photograph.
7. Learn a palette with K-means++ using a deterministic sample of up to
   24,000 reconstructed pixels. Query the nearest center with a KD-tree.
   Soft blend between reconstructed color and palette center (abstraction*.92).
8. Calculate inner and outer bands by Euclidean boundary-distance transform;
   darken/lighten while respecting neighboring colors. Enhance structural
   boundaries using the Lab gradient after smoothing.
9. Brush texture: luminance structure tensor, orientation tangent to
   contours, filtered noise sampled bilinearly at five positions along the
   tangent. In flat areas, smooth local stochastic orientation avoids
   a global sinusoidal pattern.
10. Composite in sRGB, apply plugins and global intensity. Intensity 100
    uses the full reconstruction; 0 retains the original. Original alpha
    is preserved. Rendering remains procedural.

## Default range

P=100 R=20; P=75 R=75; P=50 R=130; P=45 R=141;
P=25 R=185; P=0 R=240. The maximum is configurable up to 512 px.
Actual region growth is limited by connectivity and color similarity.
This does not guarantee preservation of every small object.

## Architecture

- config.py: parameters
- color.py: Lab and chromatic mode
- regions.py: connectivity and distance
- reconstruction.py: guide, pigment, palette, outlines, and texture
- adaptive.py: API, file operations, and composition
- lighting.py: legacy core compatibility
- masks/: extension SDK
- cli.py: script interface

Initial heuristic choices; no patent or model training is claimed.
