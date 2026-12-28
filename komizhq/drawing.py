"""Drawing facade: standalone operation or procedural session layer."""
from pathlib import Path
from .brush import adaptive_brush, adaptive_brush_image, BrushResult
from .canvas import load_image
from .core import current_project
from .layers import add_image

def draw_image(input_path,output_path,**kwargs):
    """Standalone KABA API, compatible with previous versions."""
    return adaptive_brush(input_path,output_path,**kwargs)

def cartoonize_image(input_path=None,output_path=None,*,add_to_canvas=None,pos_x=0,pos_y=0,
                     width=None,height=None,fit="contain",**kwargs):
    p=current_project(required=False)
    if input_path is None:
        if p is None or p.source_image is None:
            raise ValueError("Provide input_path or source in set_start")
        input_path=p.source_image
    if add_to_canvas is None:
        add_to_canvas=p is not None and bool(p.pages)
    if add_to_canvas and (p is None or not p.pages):
        raise RuntimeError("Call set_start and set_canvas first")
    if p is not None:
        kwargs.setdefault("masks",p.masks)
        kwargs.setdefault("registry",p.registry)
    if isinstance(input_path,(str,Path)) and output_path is not None:
        info=adaptive_brush(input_path,output_path,**kwargs)
        rendered=load_image(output_path) if add_to_canvas else None
    else:
        if output_path is None and not add_to_canvas:
            raise ValueError("Specify output_path or an active page")
        source=load_image(input_path)
        rendered,info=adaptive_brush_image(source,**kwargs)
        if output_path is not None:
            dest=Path(output_path)
            if dest.suffix.lower() in (".jpg",".jpeg") and rendered.mode=="RGBA":
                if rendered.getchannel("A").getextrema()!=(255,255):
                    raise ValueError("JPEG does not support alpha; use PNG")
                rendered=rendered.convert("RGB")
            dest.parent.mkdir(parents=True,exist_ok=True);rendered.save(dest)
            info=BrushResult(**{**info.to_dict(),"output_path":str(dest)})
    if add_to_canvas:
        if width is None and height is None:
            width=max(1,p.page.width-pos_x);height=max(1,p.page.height-pos_y)
        layer=add_image(rendered,pos_x,pos_y,width=width,height=height,fit=fit,name="KABA")
        layer.kind="drawing";layer.properties.update({"kaba":info.to_dict()})
    return info
