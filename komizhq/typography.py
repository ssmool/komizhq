"""Captions, speech balloons, and authorship. Unicode text rendered using a TrueType font."""
from pathlib import Path
import math
from PIL import Image, ImageDraw, ImageFont
import reportlab
from .canvas import Layer, color, int_value, dimensions

DEFAULT_FONT=Path(reportlab.__file__).parent/"fonts"/"Vera.ttf"

def get_font(font_ttf=None,font_size=24):
    size=int_value(font_size,"font_size",6,1024)
    return ImageFont.truetype(str(DEFAULT_FONT if font_ttf is None else font_ttf),size)

def wrap_text(text,font,max_width):
    if max_width is None:
        return text
    if max_width<=0: raise ValueError("max_width must be positive")
    lines=[]
    for para in text.split("\n"):
        # Break long words at character boundaries without losing content.
        line=""
        for word in para.split():
            candidate=(line+" "+word).strip()
            if font.getlength(candidate)<=max_width:
                line=candidate;continue
            if line:lines.append(line);line=""
            for char in word:
                if line and font.getlength(line+char)>max_width:
                    lines.append(line);line=""
                line+=char
        lines.append(line)
    return "\n".join(lines)

def caption_layer(caption,x,y,font_ttf=None,font_size=24,*,rgb="#202020",background=None,
                  padding=0,max_width=None,name="caption",kind="caption",align="left"):
    if not isinstance(caption,str) or not caption.strip() or len(caption)>10000:
        raise ValueError("Caption must contain between 1 and 10000 characters")
    p=int_value(padding,"padding",0,512)
    font=get_font(font_ttf,font_size)
    text=wrap_text(caption,font,max_width)
    spacing=max(2,font_size//6)
    d=ImageDraw.Draw(Image.new("RGB",(1,1)))
    bounds=d.multiline_textbbox((0,0),text,font=font,spacing=spacing,align=align)
    w,h=dimensions(max(1,math.ceil(bounds[2]-bounds[0]+2*p)),max(1,math.ceil(bounds[3]-bounds[1]+2*p)))
    image=Image.new("RGBA",(w,h),color(background,True) if background is not None else (0,0,0,0))
    ImageDraw.Draw(image).multiline_text((p-bounds[0],p-bounds[1]),text,font=font,
                    fill=color(rgb,True),spacing=spacing,align=align)
    return Layer(image,x,y,name,kind,properties={
        "text":caption,"rendered_text":text,"font_size":font_size,
        "font_name":Path(font_ttf).name if font_ttf else "Vera.ttf",
        "rgb":list(color(rgb,True)),"background":list(color(background,True)) if background is not None else None,
        "padding":p,"max_width":max_width,"align":align,
    })

def dialogue_layer(text,x,y,width,height,font_ttf=None,font_size=24,*,tail="bottom-left",
                   fill="#FFFFFF",stroke="#202020",text_color="#202020",stroke_width=3):
    w,h=dimensions(width,height)
    edge=int_value(stroke_width,"stroke_width",1,32)
    if tail not in ("bottom-left","bottom-right","none"): raise ValueError("Invalid tail")
    if w<40 or h<40:raise ValueError("Balloon requires at least 40 x 40 px")
    t=caption_layer(text,0,0,font_ttf,font_size,rgb=text_color,max_width=w-2*(edge+12),align="center")
    tail_h=max(8,h//6) if tail!="none" else 0
    body=h-tail_h
    if t.image.width>w-2*(edge+8) or t.image.height>body-2*(edge+8):
        raise ValueError("Dialogue does not fit; enlarge the balloon or reduce font_size")
    im=Image.new("RGBA",(w,h),(0,0,0,0));d=ImageDraw.Draw(im)
    box=(edge//2,edge//2,w-1-edge//2,body-1)
    d.rounded_rectangle(box,radius=min(w,h)//6,fill=color(fill,True),outline=color(stroke,True),width=edge)
    if tail!="none":
        px=w//4 if tail=="bottom-left" else 3*w//4
        points=[(px-10,body-edge),(px+10,body-edge),(px-14 if tail=="bottom-left" else px+14,h-1)]
        d.polygon(points,fill=color(fill,True));d.line((points[0],points[2],points[1]),fill=color(stroke,True),width=edge)
    im.alpha_composite(t.image,((w-t.image.width)//2,(body-t.image.height)//2))
    return Layer(im,x,y,"dialogue","dialogue",properties={"text":text,"font_size":font_size,"tail":tail,
            "width":w,"height":h,"fill":list(color(fill,True)),"stroke":list(color(stroke,True)),
            "text_color":list(color(text_color,True)),"stroke_width":edge,
            "font_name":Path(font_ttf).name if font_ttf else "Vera.ttf"})
