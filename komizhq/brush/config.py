from dataclasses import dataclass
from numbers import Integral, Real
import math

@dataclass(frozen=True)
class BrushConfig:
    base_range: int = 20
    max_range: int = 240
    brightness: float = 50
    shadows: float = 55
    sharpness: float = 60
    brush_intensity: float = 100
    brush_oiliness: float = 40
    brush_precision: float = 45
    abstraction: float = 88
    palette_size: int = 44
    contour_strength: float = 75
    seed: int = 42
    mode: str = "reconstruct"

    def __post_init__(self):
        for name in ("brightness","shadows","sharpness","brush_intensity","brush_oiliness",
                     "brush_precision","abstraction","contour_strength"):
            v=getattr(self,name)
            if isinstance(v,bool) or not isinstance(v,Real) or not math.isfinite(v) or not 0<=v<=100:
                raise ValueError(f"{name} must be numeric, finite, and between 0 and 100")
        for name in ("base_range","max_range","palette_size","seed"):
            v=getattr(self,name)
            if isinstance(v,bool) or not isinstance(v,Integral):
                raise ValueError(f"{name} must be an integer")
        if not 4<=self.base_range<=self.max_range<=512:
            raise ValueError("Required: 4 <= base_range <= max_range <= 512")
        if not 2<=self.palette_size<=128:
            raise ValueError("palette_size must be between 2 and 128")
        if not 0<=self.seed<2**32:
            raise ValueError("seed must be between 0 and 2**32 - 1")
        if self.mode not in ("reconstruct","legacy"):
            raise ValueError("mode must be reconstruct or legacy")

    @property
    def adaptive_range(self):
        return int(round(self.base_range+(self.max_range-self.base_range)*(1-self.brush_precision/100)))

    @property
    def color_tolerance(self):
        if self.mode=="legacy":
            return 7+22*(1-self.brush_precision/100)
        return 10+34*(1-self.brush_precision/100)

    @property
    def stride(self):
        if self.mode=="legacy":
            return max(1,int(self.base_range*.65))
        return max(1,int(self.base_range*.65),min(self.base_range*2, int(self.adaptive_range*.26)))
