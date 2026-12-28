import numpy as np
from scipy import ndimage
from .registry import MaskLayer

def coords(ctx):
    return np.ogrid[:ctx.rgb.shape[0], :ctx.rgb.shape[1]]

def gray(rgb):
    return rgb @ np.array([.2126,.7152,.0722],np.float32)

def noise(ctx):
    return np.random.default_rng(ctx.seed).random(ctx.rgb.shape[:2], dtype=np.float32)

def layer(rgb, opacity):
    return MaskLayer(np.clip(rgb,0,1).astype(np.float32), np.clip(opacity,0,1).astype(np.float32))

def uniform(ctx, value):
    return np.full(ctx.rgb.shape[:2], value, np.float32)

def edge(ctx):
    L=gray(ctx.original)
    return np.clip(np.hypot(ndimage.sobel(L,axis=0),ndimage.sobel(L,axis=1))*.65,0,1)
