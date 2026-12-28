from .common import *
from ..reconstruction import directional_grain
def apply(ctx):
    g=gray(ctx.rgb)
    tex=directional_grain(g*100,ctx.seed)
    shade=np.maximum(0, .8-g)
    value=np.clip(.18+.78*g-.13*np.maximum(tex,0)*shade,0,1)
    return layer(np.repeat(value[...,None],3,axis=2),uniform(ctx,.92))
