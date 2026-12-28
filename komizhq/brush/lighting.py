"""Tone adjustment and brush microtexture effects."""
import numpy as np
from scipy import ndimage

def render_region(lab, sample, mask, inner, outer, distance, tolerance, config, grain):
    # Region adaptation: retain part of the original color and local lighting.
    oil = config.brush_oiliness/100
    mix = (.56 + .27*oil)
    target = lab + (sample-lab)*(mix*mask[...,None])
    # Do not replace the outer region color with the core color.
    similar = np.clip(1.0 - (distance-tolerance)/max(tolerance*.65,1), 0, 1)
    halo = outer*similar
    # Use L* instead of RGB, preserving a/b during illumination.
    L = target[...,0]
    L -= inner*(config.shadows/100)*18.0
    L += halo*(3.0+7.0*oil)
    L += grain*oil*2.0*mask
    target[...,0] = np.clip(L,0,100)
    return target, halo

def global_tones(lab, valid, config):
    out = lab.copy()
    L = out[...,0]
    # Global brightness +/- 24 L* points, with 50 as neutral.
    L += (config.brightness-50)*.48
    # Local unsharp mask; calculation normalized for transparency.
    sigma = 1.0
    if config.sharpness:
        den = ndimage.gaussian_filter(valid.astype(np.float32), sigma)
        smooth = ndimage.gaussian_filter(np.where(valid, L, 0), sigma)/np.maximum(den,1e-6)
        L += np.clip(L-smooth,-12,12)*(config.sharpness/100)*.45*valid
    out[...,0] = np.clip(L,0,100)
    return out

def brush_grain(shape, seed):
    h,w=shape
    rng=np.random.default_rng(seed)
    yy,xx=np.ogrid[:h,:w]
    return (.55*np.sin(.24*xx+.72*yy) + .25*np.sin(.1*xx-1.25*yy)
            + .2*rng.normal(size=shape)).astype(np.float32)
