"""Simple borders for comic panels."""
from PIL import Image, ImageDraw
from .canvas import Layer, color, dimensions, int_value

def panel_layer(x,y,width,height,*,stroke="#202020",stroke_width=4,fill=None,name="panel"):
    w,h=dimensions(width,height)
    s=int_value(stroke_width,"stroke_width",1,min(w,h))
    bg=color(fill,True) if fill is not None else (0,0,0,0)
    img=Image.new("RGBA",(w,h),bg)
    ImageDraw.Draw(img).rectangle((0,0,w-1,h-1),outline=color(stroke,True),width=s)
    return Layer(img,x,y,name,"panel",properties={"stroke":list(color(stroke,True)),
                     "stroke_width":s,"fill":list(color(fill,True)) if fill else None})
