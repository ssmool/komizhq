"""Optional procedural masks with no external asset dependencies."""
from .registry import MaskRegistry, MaskContext, MaskLayer
from . import oil, watercolor, pencil, ink, pastel, comic

BUILTINS = {
    "oil": oil.apply, "watercolor": watercolor.apply,
    "pencil": pencil.apply, "ink": ink.apply,
    "pastel": pastel.apply, "comic": comic.apply,
}
__all__ = ["MaskRegistry","MaskContext","MaskLayer"]
