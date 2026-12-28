"""Per-page raster PDF, physical size, trim/bleed, and basic preflight."""
from pathlib import Path
from io import BytesIO
from numbers import Real
import math
import numpy as np
from PIL import Image
from reportlab.pdfgen import canvas as pdfcanvas
from reportlab.lib.utils import ImageReader
from .core import current_project

def _bleed_value(value):
    if isinstance(value,bool) or not isinstance(value,Real) or not math.isfinite(value) or not 0<=value<=10:
        raise ValueError("bleed_mm must be between 0 and 10")
    return float(value)

def preflight(*,project=None,minimum_dpi=300):
    p=current_project() if project is None else project
    issues=[]
    for i,pg in enumerate(p.pages,1):
        if pg.dpi<minimum_dpi:issues.append({"page":i,"level":"warning","message":f"Declared DPI {pg.dpi}, below {minimum_dpi}"})
        for l in pg.layers:
            if not l.visible:continue
            if l.x<0 or l.y<0 or l.x+l.image.width>pg.width or l.y+l.image.height>pg.height:
                issues.append({"page":i,"layer":l.name,"level":"warning","message":"Layer extends beyond the canvas"})
            if l.kind in ("image","drawing"):
                try:scale=max(float(l.properties.get("scale_x",1)),float(l.properties.get("scale_y",1)))
                except (ValueError,TypeError):scale=1
                if scale>0 and pg.dpi/scale<minimum_dpi:
                    issues.append({"page":i,"layer":l.name,"level":"warning","message":f"Approximate effective image resolution: {pg.dpi/scale:.0f} DPI"})
            if l.kind=="qrcode" and l.properties.get("module_px",0)<3:
                issues.append({"page":i,"layer":l.name,"level":"warning","message":"QR has fewer than 3 pixels per module"})
    return issues

def pdf_bytes(project,*,bleed_mm=0,title=None):
    if not project.pages:raise ValueError("Project has no pages")
    bleed=_bleed_value(bleed_mm)
    stream=BytesIO()
    c=pdfcanvas.Canvas(stream,pageCompression=1)
    c.setTitle(title or project.title)
    c.setCreator("KomizHQ 0.3.1")
    if project.metadata.get("author"):c.setAuthor(str(project.metadata["author"]))
    for pg in project.pages:
        im=pg.render()
        b=round(bleed*pg.dpi/25.4)
        if b:
            # Extend boundary pixels into the bleed; do not invent details.
            im=Image.fromarray(np.pad(np.asarray(im),((b,b),(b,b),(0,0)),mode="edge"))
        factor=72/pg.dpi
        full_w,full_h=im.width*factor,im.height*factor
        inset=b*factor
        c.setPageSize((full_w,full_h))
        c.setTrimBox((inset,inset,full_w-inset,full_h-inset))
        c.setBleedBox((0,0,full_w,full_h))
        c.drawImage(ImageReader(im),0,0,full_w,full_h)
        c.showPage()
    c.save()
    return stream.getvalue()

def save_to_pdf(output_path="comic.pdf",*,bleed_mm=0,project=None,title=None):
    p=current_project() if project is None else project
    data=pdf_bytes(p,bleed_mm=bleed_mm,title=title)
    dest=Path(output_path)
    if dest.suffix.lower()!=".pdf":raise ValueError("Use the .pdf extension")
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_bytes(data)
    return dest
