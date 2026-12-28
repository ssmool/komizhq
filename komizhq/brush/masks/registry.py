"""Mask extension contract v1. Installed code must be trusted."""
from dataclasses import dataclass
from importlib import metadata
import numpy as np

@dataclass(frozen=True)
class MaskContext:
    rgb: np.ndarray        # H x W x 3, float32 [0, 1], sRGB
    original: np.ndarray   # original photograph, same shape and scale
    seed: int

@dataclass(frozen=True)
class MaskLayer:
    rgb: np.ndarray        # target color H x W x 3, [0, 1]
    opacity: np.ndarray    # H x W, [0, 1]

class MaskRegistry:
    GROUP = "komizhq.masks.v1"
    def __init__(self, include_builtin=True):
        self._plugins = {}
        if include_builtin:
            from . import BUILTINS
            for name, fn in BUILTINS.items():
                self.register(name, fn)

    def register(self, name, function):
        if not isinstance(name,str) or not name or not callable(function):
            raise ValueError("A name and a function are required")
        if name in self._plugins:
            raise ValueError(f"Mask already registered: {name}")
        self._plugins[name] = function

    def names(self):
        return tuple(sorted(self._plugins))

    def load_installed(self, name):
        """Load ONLY the explicitly requested entry point."""
        matches = list(metadata.entry_points(group=self.GROUP, name=name))
        if len(matches) != 1:
            raise ValueError(f"Expected exactly one installed plugin for {name!r}; found {len(matches)}")
        if name in self._plugins:
            raise ValueError(f"Mask already registered: {name}")
        self.register(name, matches[0].load())

    def apply(self, name, image, original, strength, seed):
        if name not in self._plugins:
            raise ValueError(f"Unknown mask: {name}. Available: {', '.join(self.names())}")
        if not np.isfinite(strength) or not 0 <= strength <= 100:
            raise ValueError("Mask strength must be between 0 and 100")
        rgb = np.array(image, dtype=np.float32, copy=True)
        src = np.array(original, dtype=np.float32, copy=True)
        rgb.setflags(write=False)
        src.setflags(write=False)
        layer = self._plugins[name](MaskContext(rgb, src, seed))
        if not isinstance(layer, MaskLayer):
            raise TypeError("The plugin must return a MaskLayer")
        dest = np.asarray(layer.rgb, dtype=np.float32)
        opacity = np.asarray(layer.opacity, dtype=np.float32)
        if dest.shape != rgb.shape or opacity.shape != rgb.shape[:2]:
            raise ValueError("Invalid plugin layer dimensions")
        if not np.isfinite(dest).all() or not np.isfinite(opacity).all():
            raise ValueError("Plugin returned NaN or infinity")
        if np.any((dest < 0) | (dest > 1)) or np.any((opacity < 0) | (opacity > 1)):
            raise ValueError("Plugin color and opacity must be in [0, 1]")
        a = opacity[...,None]*float(strength)/100
        return (rgb*(1-a)+dest*a).astype(np.float32)
