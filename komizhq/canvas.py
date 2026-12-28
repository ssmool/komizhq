"""RGB canvas, RGBA layers, and deterministic composition in pixel coordinates."""
from dataclasses import dataclass, field
from numbers import Integral, Real
from pathlib import Path
from PIL import Image, ImageColor, ImageOps
import math, uuid

MAX_PAGE_PIXELS=32_000_000
MAX_DIM=12000
MAX_LAYERS=128

def int_value(value, name, minimum=None, maximum=None):
    if isinstance(value,bool) or not isinstance(value,Integral):
        raise TypeError(f"{name} must be an integer")
    value=int(value)
    if minimum is not None and value<minimum or maximum is not None and value>maximum:
        raise ValueError(f"{name} outside the allowed range")
    return value

def color(value, alpha=False):
    target="RGBA" if alpha else "RGB"
    if isinstance(value,str):
        return ImageColor.getcolor(value,target)
    if not isinstance(value,(list,tuple)) or len(value) not in ((3,4) if alpha else (3,)):
        raise ValueError("Color must be a HEX value, name, or RGB/RGBA sequence")
    result=tuple(int_value(v,"RGB component",0,255) for v in value)
    return result+(255,) if alpha and len(result)==3 else result

def dimensions(width,height):
    w=int_value(width,"width",1,MAX_DIM);h=int_value(height,"height",1,MAX_DIM)
    if w*h>MAX_PAGE_PIXELS:
        raise ValueError("Canvas/image exceeds this version's 32 MP limit")
    return w,h

def load_image(source):
    if isinstance(source,Image.Image):
        dimensions(*source.size)
        return ImageOps.exif_transpose(source).convert("RGBA")
    with Image.open(Path(source)) as img:
        dimensions(*img.size)
        return ImageOps.exif_transpose(img).convert("RGBA")

@dataclass
class Layer:
    image: Image.Image=field(repr=False)
    x: int=0
    y: int=0
    name: str="layer"
    kind: str="image"
    opacity: float=100
    visible: bool=True
    properties: dict=field(default_factory=dict)
    id: str=field(default_factory=lambda:uuid.uuid4().hex)

    def __post_init__(self):
        dimensions(*self.image.size)
        self.image=self.image.convert("RGBA")
        self.x=int_value(self.x,"x",-MAX_DIM,MAX_DIM)
        self.y=int_value(self.y,"y",-MAX_DIM,MAX_DIM)
        self.set_opacity(self.opacity)
        if not isinstance(self.name,str) or not isinstance(self.kind,str):
            raise TypeError("Layer name and type must be strings")
        if not isinstance(self.visible,bool):
            raise TypeError("visible must be a boolean")
        if not isinstance(self.properties,dict):
            raise TypeError("properties must be a dictionary")
        if not isinstance(self.id,str) or len(self.id)!=32 or any(c not in "0123456789abcdef" for c in self.id):
            raise ValueError("Invalid layer ID")

    def set_opacity(self, value):
        if isinstance(value,bool) or not isinstance(value,Real) or not math.isfinite(value) or not 0<=value<=100:
            raise ValueError("opacity must be between 0 and 100")
        self.opacity=float(value)

@dataclass
class Page:
    width: int
    height: int
    rgb: tuple=(255,255,255)
    dpi: int=300
    layers: list=field(default_factory=list)
    name: str="page"

    def __post_init__(self):
        self.width,self.height=dimensions(self.width,self.height)
        self.rgb=color(self.rgb)
        self.dpi=int_value(self.dpi,"dpi",36,1200)

    def add(self,layer):
        if not isinstance(layer,Layer):
            raise TypeError("Expected a Layer")
        if len(self.layers)>=MAX_LAYERS:
            raise ValueError("Limit of 128 layers per page")
        if any(x.id==layer.id for x in self.layers):
            raise ValueError("Duplicate layer ID")
        self.layers.append(layer)
        return layer

    def render(self):
        out=Image.new("RGBA",(self.width,self.height),self.rgb+(255,))
        for layer in self.layers:
            if not layer.visible or layer.opacity==0:
                continue
            im=layer.image
            # Explicitly clip negative coordinates and areas outside the canvas.
            left=max(0,layer.x);top=max(0,layer.y)
            right=min(self.width,layer.x+im.width);bottom=min(self.height,layer.y+im.height)
            if right<=left or bottom<=top:
                continue
            crop=im.crop((left-layer.x,top-layer.y,right-layer.x,bottom-layer.y))
            if layer.opacity!=100:
                crop.putalpha(crop.getchannel("A").point(lambda v:round(v*layer.opacity/100)))
            out.alpha_composite(crop,(left,top))
        return out.convert("RGB")

def image_layer(source,x=0,y=0,width=None,height=None,fit="contain",name="image",opacity=100):
    img=load_image(source)
    original_size=img.size
    scale_x=scale_y=1.0
    if fit not in ("contain","cover","stretch"):
        raise ValueError("fit must be contain, cover, or stretch")
    if width is not None or height is not None:
        if width is None:
            width=max(1,round(img.width*height/img.height))
        if height is None:
            height=max(1,round(img.height*width/img.width))
        size=dimensions(width,height)
        # contain fills the entire box with transparency and centered alignment.
        if fit=="contain":
            scale_x=scale_y=min(size[0]/img.width,size[1]/img.height)
            thumb=ImageOps.contain(img,size,Image.Resampling.LANCZOS)
            box=Image.new("RGBA",size,(0,0,0,0))
            box.alpha_composite(thumb,((size[0]-thumb.width)//2,(size[1]-thumb.height)//2))
            img=box
        elif fit=="cover":
            scale_x=scale_y=max(size[0]/img.width,size[1]/img.height)
            img=ImageOps.fit(img,size,Image.Resampling.LANCZOS)
        else:
            scale_x,scale_y=size[0]/img.width,size[1]/img.height
            img=img.resize(size,Image.Resampling.LANCZOS)
    return Layer(img,x,y,name,"image",opacity,properties={"source_width":original_size[0],
                 "source_height":original_size[1],"scale_x":scale_x,"scale_y":scale_y,"fit":fit})
