# KomizHQ Mask SDK v1

The contract uses MaskContext and MaskLayer, imported from komizhq.brush.

- context.rgb: current normalized float32 RGB, shape (H,W,3), read-only.
- context.original: normalized source RGB, same shape, read-only.
- context.seed: reproducible integer seed.
- MaskLayer.rgb: target RGB in [0,1], shape (H,W,3).
- MaskLayer.opacity: influence mask in [0,1], shape (H,W).
- The engine applies plugin strength to opacity.
- Returned shapes, ranges, and finite values are validated.
- Global brush intensity is applied last and preserves alpha.

Manual registration:

```python
import numpy as np
from komizhq.brush import MaskRegistry, MaskLayer
from komizhq import draw_image

def soft_ink(ctx):
    return MaskLayer(ctx.rgb * .90, np.ones(ctx.rgb.shape[:2], np.float32))

registry = MaskRegistry()
registry.register("soft_ink", soft_ink)
draw_image("photo.jpg", "ink.png", registry=registry, masks=["soft_ink"])
```

Plugin distributed as a Python package:

```toml
[project.entry-points."komizhq.masks.v1"]
crosshatch = "komizhq_crosshatch:apply"
```

After installing the package with pip from a trusted directory:

```python
registry.load_installed("crosshatch")
```

The full example is in examples/plugin_crosshatch/. The core never
executes code from packages automatically. No process isolation or
signature verification exists at this stage. Installing or executing plugins
of unknown origin may compromise the environment.
