"""KABA engine: sampling, chromatic region growth, boundaries, and composition."""
from dataclasses import dataclass, asdict
from pathlib import Path
import time
import numpy as np
from PIL import Image, ImageOps
from .config import BrushConfig
from .color import rgb_to_lab, lab_to_rgb, weighted_color_mode
from .regions import bounds, centers, grow_color_region, boundary_bands, overlap_weights
from .lighting import render_region, global_tones, brush_grain
from .masks import MaskRegistry
from .reconstruction import reconstruct_regions

@dataclass(frozen=True)
class BrushResult:
    width: int
    height: int
    adaptive_range: int
    color_tolerance: float
    regions: int
    covered_fraction: float
    elapsed_seconds: float
    masks: tuple[str,...]
    output_path: str | None = None
    mode: str = "reconstruct"

    def to_dict(self):
        return asdict(self)

def _process(image, config, masks, mask_strength, registry):
    t0=time.perf_counter()
    has_alpha = "A" in image.getbands() or "transparency" in image.info
    mode = "RGBA" if has_alpha else "RGB"
    arr=np.asarray(image.convert(mode),dtype=np.uint8)
    rgb=arr[...,:3]
    h,w=rgb.shape[:2]
    valid=arr[...,3]>0 if has_alpha else np.ones((h,w),bool)
    if not 0 <= mask_strength <= 100:
        raise ValueError("mask_strength must be between 0 and 100")
    registry=registry if registry is not None else MaskRegistry()
    for name in masks:
        if name not in registry.names():
            raise ValueError(f"Unknown mask: {name}")
    if config.brush_intensity==0 or not valid.any():
        info=BrushResult(w,h,config.adaptive_range,config.color_tolerance,0,0.0,
                         time.perf_counter()-t0,masks,mode=config.mode)
        return Image.fromarray(arr.copy()),info

    lab=rgb_to_lab(rgb)
    if config.mode=="reconstruct":
        mapped,regions,covered,_=reconstruct_regions(rgb,lab,valid,config)
    else:
        total=np.zeros_like(lab)
        weights=np.zeros((h,w),np.float32)
        covered=np.zeros((h,w),bool)
        grain=brush_grain((h,w),config.seed)
        regions=0

        for cy in centers(h,config.stride):
            ty=bounds(cy,config.base_range,h)
            for cx in centers(w,config.stride):
                tx=bounds(cx,config.base_range,w)
                principal=weighted_color_mode(lab[ty,tx],rgb[ty,tx],valid[ty,tx])
                if principal is None:
                    continue
                sy=ty.start+principal.y
                sx=tx.start+principal.x
                ry=bounds(sy,config.adaptive_range,h)
                rx=bounds(sx,config.adaptive_range,w)
                ly,lx=sy-ry.start,sx-rx.start
                local=lab[ry,rx]
                vm=valid[ry,rx]
                region,distance=grow_color_region(local,vm,principal.lab,ly,lx,config.color_tolerance)
                if not region.any():
                    continue
                inner,outer=boundary_bands(region,vm,config.sharpness)
                rendered,halo=render_region(local,principal.lab,region,inner,outer,distance,
                                             config.color_tolerance,config,grain[ry,rx])
                weight=overlap_weights(region.shape,ly,lx)*(region+.35*halo)
                total[ry,rx] += rendered*weight[...,None]
                weights[ry,rx] += weight
                covered[ry,rx] |= region
                regions += 1

        # Pixels outside dominant regions (fine lines and details) retain their original color.
        mapped=lab.copy()
        take=weights>1e-5
        mapped[take]=total[take]/weights[take,None]
        mapped=global_tones(mapped,valid,config)
    painted=lab_to_rgb(mapped).astype(np.float32)/255
    source=rgb.astype(np.float32)/255
    for i,name in enumerate(masks):
        painted=registry.apply(name,painted,source,mask_strength,(config.seed+i)%2**32)

    alpha=config.brush_intensity/100
    mixed=np.clip(np.rint((source*(1-alpha)+painted*alpha)*255),0,255).astype(np.uint8)
    mixed[~valid]=rgb[~valid]
    if has_alpha:
        mixed=np.dstack((mixed,arr[...,3]))
    result=BrushResult(w,h,config.adaptive_range,config.color_tolerance,regions,
                       float(np.count_nonzero(covered & valid)/np.count_nonzero(valid)),
                       time.perf_counter()-t0,masks,mode=config.mode)
    return Image.fromarray(mixed),result

def adaptive_brush_image(image, *, config=None, masks=(), mask_strength=70, registry=None, **controls):
    """Pillow image -> (Pillow image, BrushResult). Does not modify the input."""
    if config is not None and controls:
        raise ValueError("Use either config or named controls, not both")
    config=BrushConfig(**controls) if config is None else config
    if not isinstance(config, BrushConfig):
        raise TypeError("config must be a BrushConfig")
    if isinstance(masks,str):
        masks=(masks,)
    return _process(ImageOps.exif_transpose(image),config,tuple(masks),mask_strength,registry)

def adaptive_brush(input_path, output_path, *, config=None, masks=(), mask_strength=70,
                   registry=None, **controls):
    """Process a local photo, save the final image, and return BrushResult."""
    src,dst=Path(input_path),Path(output_path)
    if src.resolve()==dst.resolve():
        raise ValueError("Use a different output path to preserve the original")
    with Image.open(src) as image:
        out,result=adaptive_brush_image(image,config=config,masks=masks,mask_strength=mask_strength,
                                        registry=registry,**controls)
    if dst.suffix.lower() in (".jpg",".jpeg") and out.mode=="RGBA":
        raise ValueError("JPEG does not support transparency; choose PNG, TIFF, or WEBP")
    dst.parent.mkdir(parents=True,exist_ok=True)
    out.save(dst)
    return BrushResult(**{**result.to_dict(),"output_path":str(dst)})
