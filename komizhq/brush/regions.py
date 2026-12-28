"""Connected region growth and chromatic boundary geometry."""
import numpy as np
from scipy import ndimage
from .color import delta_e

CROSS = ndimage.generate_binary_structure(2,1)

def bounds(center, extent, limit):
    start = max(0, int(center) - extent//2)
    end = min(limit, int(center) - extent//2 + extent)
    return slice(start, end)

def centers(length, stride):
    # Ensure the first and last pixels are within coverage.
    vals = list(range(0,length,stride))
    if vals[-1] != length-1:
        vals.append(length-1)
    return vals

def grow_color_region(lab, valid, sample, sy, sx, tolerance):
    """4-connected component, without jumping across incompatible color regions."""
    distance = delta_e(lab, sample)
    allowed = (distance <= tolerance) & valid
    if not allowed[sy,sx]:
        return np.zeros_like(allowed), distance
    labels, _ = ndimage.label(allowed, structure=CROSS)
    return labels == labels[sy,sx], distance

def boundary_bands(mask, valid, sharpness):
    """Inner boundary and outer highlight; crop edges are not object outlines."""
    inner = mask & ndimage.binary_dilation(~mask & valid, structure=CROSS)
    outer = (~mask & valid) & ndimage.binary_dilation(mask, structure=CROSS)
    width = .65 + 2.3*(1-sharpness/100)
    def band(seed):
        if not seed.any():
            return np.zeros(mask.shape, np.float32)
        d = ndimage.distance_transform_edt(~seed)
        return np.exp(-.5*(d/width)**2).astype(np.float32)
    return band(inner)*mask, band(outer)*(~mask & valid)

def overlap_weights(shape, y, x):
    """Continuous seed-centered window with a minimum weight for boundary coverage."""
    h,w = shape
    yy,xx = np.ogrid[:h,:w]
    sy = max(y,h-1-y,1)*.62
    sx = max(x,w-1-x,1)*.62
    return (.025 + .975*np.exp(-.5*(((yy-y)/sy)**2+((xx-x)/sx)**2))).astype(np.float32)
