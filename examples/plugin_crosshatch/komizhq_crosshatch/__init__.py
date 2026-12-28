"""Example of local-contrast hatching applied only to shadows."""
import numpy as np
from komizhq.brush import MaskLayer
from scipy import ndimage as ndi

def apply(context):
    h,w=context.rgb.shape[:2]
    y,x=np.ogrid[:h,:w]
    lum=context.rgb.mean(axis=-1)
    shadow=np.clip((.67-lum)/.67,0,1)
    # Variable phase and crosshatching only in deep shadows.
    phase=ndi.gaussian_filter(np.random.default_rng(context.seed).standard_normal((h,w)),8)*8
    hatch=((x+y+phase)%9<1.5) | (((x-y+phase)%13<1.6) & (shadow>.65))
    return MaskLayer(context.rgb*.22,np.asarray(hatch*shadow*.65,dtype=np.float32))
