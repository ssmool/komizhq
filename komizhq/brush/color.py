"""sRGB <-> CIELAB D65 conversion and weighted chromatic mode."""
import numpy as np
from dataclasses import dataclass

_RGB_XYZ = np.array([[.4124564,.3575761,.1804375],
                     [.2126729,.7151522,.0721750],
                     [.0193339,.1191920,.9503041]], dtype=np.float32)
_XYZ_RGB = np.linalg.inv(_RGB_XYZ).astype(np.float32)
_WHITE = np.array([.95047, 1.0, 1.08883], dtype=np.float32)
_DELTA = 6/29

def rgb_to_lab(rgb):
    a = np.asarray(rgb, dtype=np.float32) / 255
    linear = np.where(a <= .04045, a/12.92, ((a+.055)/1.055)**2.4)
    xyz = (linear @ _RGB_XYZ.T) / _WHITE
    f = np.where(xyz > _DELTA**3, np.cbrt(xyz), xyz/(3*_DELTA**2)+4/29)
    return np.stack((116*f[...,1]-16, 500*(f[...,0]-f[...,1]),
                     200*(f[...,1]-f[...,2])), axis=-1).astype(np.float32)

def lab_to_rgb(lab):
    a = np.asarray(lab, dtype=np.float32)
    fy = (a[...,0]+16)/116
    f = np.stack((fy+a[...,1]/500, fy, fy-a[...,2]/200), axis=-1)
    xyz = np.where(f > _DELTA, f**3, 3*_DELTA**2*(f-4/29))*_WHITE
    linear = xyz @ _XYZ_RGB.T
    srgb = np.where(linear <= .0031308, 12.92*linear,
                    1.055*np.maximum(linear, 0)**(1/2.4)-.055)
    return np.clip(np.rint(srgb*255), 0, 255).astype(np.uint8)

def delta_e(lab, reference):
    return np.sqrt(np.sum((lab-reference)**2, axis=-1))

def to_hex(rgb):
    return "#" + "".join(f"{int(v):02X}" for v in rgb)

@dataclass(frozen=True)
class ColorSample:
    lab: np.ndarray
    rgb: np.ndarray
    y: int
    x: int
    hex: str

def weighted_color_mode(lab, rgb, valid=None, sigma=None):
    """Group Lab values into bins (8,12,12); select the Gaussian-weighted mode and an ACTUAL color.
    The representative pixel coordinates are relative to the window.
    Return None if the region contains no valid pixels.
    """
    h, w = lab.shape[:2]
    if h == 0 or w == 0:
        return None
    valid = np.ones((h,w), bool) if valid is None else np.asarray(valid, bool)
    if not valid.any():
        return None
    ys, xs = np.indices((h,w))
    d2 = (ys-(h-1)/2)**2 + (xs-(w-1)/2)**2
    sig = max(1.0, min(h,w)/3.0) if sigma is None else float(sigma)
    if sig <= 0:
        raise ValueError("sigma must be positive")
    weight = np.exp(-d2/(2*sig**2))
    yy, xx = np.nonzero(valid)
    vals = lab[yy,xx]
    bins = np.floor(vals / np.array([8,12,12])).astype(np.int16)
    _, inv = np.unique(bins, axis=0, return_inverse=True)
    scores = np.bincount(inv, weights=weight[yy,xx])
    group = inv == int(np.argmax(scores))
    group_indices = np.flatnonzero(group)
    member_weights = weight[yy[group],xx[group]]
    mean = np.average(vals[group], axis=0, weights=member_weights)
    # Resolve ties by representativeness and proximity to the center.
    cost = np.sum((vals[group]-mean)**2, axis=1) + .02*d2[yy[group],xx[group]]
    idx = group_indices[int(np.argmin(cost))]
    y, x = int(yy[idx]), int(xx[idx])
    actual = np.asarray(rgb[y,x], dtype=np.uint8).copy()
    return ColorSample(lab[y,x].copy(), actual, y, x, to_hex(actual))
