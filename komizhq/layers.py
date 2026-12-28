"""Procedural API for layers, order, visibility, and opacity."""
from .core import current_project
from .canvas import image_layer, Layer, int_value, MAX_DIM
from .panels import panel_layer
from .typography import caption_layer, dialogue_layer
from .qrcode import qr_layer

def add_image(source,pos_x=0,pos_y=0,*,width=None,height=None,fit="contain",name="image",opacity=100):
    return current_project().page.add(image_layer(source,pos_x,pos_y,width,height,fit,name,opacity))

def add_panel(pos_x,pos_y,width,height,**kwargs):
    return current_project().page.add(panel_layer(pos_x,pos_y,width,height,**kwargs))

def add_caption(caption,pos_x,pos_y,font_ttf=None,font_size=24,**kwargs):
    return current_project().page.add(caption_layer(caption,pos_x,pos_y,font_ttf,font_size,**kwargs))

def add_dialogue(text,pos_x,pos_y,width,height,font_ttf=None,font_size=24,**kwargs):
    return current_project().page.add(dialogue_layer(text,pos_x,pos_y,width,height,font_ttf,font_size,**kwargs))

def add_qrcode(url,pos_x=None,pos_y=None,*,size=160):
    p=current_project().page
    size=int_value(size,"size",1,4096)
    x=p.width-size-16 if pos_x is None else pos_x
    y=p.height-size-16 if pos_y is None else pos_y
    if x<0 or y<0 or x+size>p.width or y+size>p.height:
        raise ValueError("QR code must fit entirely inside the canvas")
    return p.add(qr_layer(url,x,y,size))

def add_sign(author,email="",*,pos_x=16,pos_y=None,font_ttf=None,font_size=20,rgb="#202020"):
    """Visual authorship credit, not a digital/cryptographic signature."""
    if not isinstance(author,str) or not author.strip():raise ValueError("Author is required")
    if not isinstance(email,str):raise ValueError("Email must be a string")
    p=current_project()
    text=author+(f" · {email}" if email else "")
    layer=caption_layer(text,pos_x,0 if pos_y is None else pos_y,font_ttf,font_size,rgb=rgb,
                        max_width=max(1,p.page.width-pos_x-16),name="signature",kind="signature")
    if pos_y is None:layer.y=max(0,p.page.height-layer.image.height-16)
    layer.properties.update(author=author,email=email)
    p.metadata["author"]=author
    if email:p.metadata["author_email"]=email
    return p.page.add(layer)

def _find(layer_id):
    p=current_project().page
    for i,l in enumerate(p.layers):
        if l.id==layer_id or l is layer_id:return p,i,l
    raise KeyError("Layer not found")

def move_layer(layer_id,pos_x,pos_y):
    _,_,l=_find(layer_id)
    l.x=int_value(pos_x,"pos_x",-MAX_DIM,MAX_DIM);l.y=int_value(pos_y,"pos_y",-MAX_DIM,MAX_DIM)
    return l

def set_layer_visibility(layer_id,visible):
    if not isinstance(visible,bool):raise TypeError("visible must be a boolean")
    _,_,l=_find(layer_id);l.visible=visible;return l

def set_layer_opacity(layer_id,opacity):
    _,_,l=_find(layer_id);l.set_opacity(opacity);return l

def reorder_layer(layer_id,index):
    p,i,l=_find(layer_id)
    index=int_value(index,"index",0,len(p.layers)-1)
    p.layers.pop(i);p.layers.insert(index,l);return l

def remove_layer(layer_id):
    p,i,l=_find(layer_id);p.layers.pop(i);return l

def edit_caption(layer_id,text,*,font_ttf=None,font_size=None):
    """Recreate an editable caption layer; image and position are not flattened."""
    p,i,l=_find(layer_id)
    if l.kind!="caption":raise ValueError("Layer is not a caption")
    props=l.properties
    if font_ttf is None and props.get("font_name")!="Vera.ttf":
        raise ValueError("Provide the original font_ttf to edit this caption")
    n=caption_layer(text,l.x,l.y,font_ttf,props["font_size"] if font_size is None else font_size,
               rgb=props["rgb"],background=props["background"],padding=props["padding"],
               max_width=props["max_width"],name=l.name,align=props["align"])
    n.id=l.id;n.opacity=l.opacity;n.visible=l.visible;p.layers[i]=n
    return n
