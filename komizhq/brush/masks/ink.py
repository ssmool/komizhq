from .common import *
from ..reconstruction import edge_field
from ..color import rgb_to_lab
def apply(ctx):
    lab=rgb_to_lab(ctx.rgb*255)
    strength=edge_field(lab,np.ones(lab.shape[:2],bool),65)
    return layer(ctx.rgb*.22,np.clip(strength*.8,0,1))
