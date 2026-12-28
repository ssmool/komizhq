from .common import gray, layer, uniform
from ..reconstruction import directional_grain
def apply(ctx):
    # Elongated pigment texture following the reconstructed image structure.
    texture=directional_grain(gray(ctx.rgb)*100,ctx.seed)*.028
    return layer(ctx.rgb+texture[...,None], uniform(ctx,.85))
