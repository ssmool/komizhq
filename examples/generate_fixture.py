"""Generate a synthetic reference image (not a photograph) and demonstrate the plugins."""
from pathlib import Path
import sys
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from komizhq import draw_image
from komizhq.brush import MaskRegistry

def fixture(w=320,h=240):
    y,x=np.mgrid[:h,:w]
    base=np.zeros((h,w,3),np.float32)
    light=1-((x-70)**2+(y-50)**2)/(w*w*1.8)
    base[:]=np.array([210,193,164])*np.clip(light[...,None],.6,1)
    table=y>174
    base[table]=np.stack([161+11*np.sin(y*.35),117+6*np.sin(y*.35),80+3*np.sin(y*.35)],axis=-1)[table]
    def ell(cx,cy,rx,ry,color):
        r=((x-cx)/rx)**2+((y-cy)/ry)**2
        m=r<1
        shade=np.clip(.55+.60*np.exp(-((x-cx+rx*.3)**2+(y-cy+ry*.35)**2)/(rx*ry*.8))+.1*(1-r),.45,1.15)
        base[m]=np.array(color)*shade[m,None]
    ell(153,180,79,18,[88,65,54])
    ell(132,131,56,53,[232,73,53])
    ell(186,137,47,47,[225,157,59])
    ell(88,154,31,29,[116,151,63])
    ell(133,78,22,6,[67,118,55])
    ell(183,90,17,5,[77,111,54])
    base+=np.random.default_rng(18).normal(0,1.5,base.shape)
    result=Image.fromarray(np.clip(base,0,255).astype(np.uint8))
    d=ImageDraw.Draw(result)
    d.line([(130,82),(132,71),(135,66)],fill=(74,45,28),width=3)
    d.line([(185,93),(182,83)],fill=(69,54,30),width=3)
    return result

def main():
    dest=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent/"output"
    dest.mkdir(parents=True,exist_ok=True)
    src=dest/"original_fixture.png"; fixture().save(src)
    results={}
    paths=[("Original (fixture)",src)]
    for name in ["kaba",*MaskRegistry().names()]:
        path=dest/(name+".png")
        result=draw_image(src,path,masks=[] if name=="kaba" else [name],mask_strength=85,
                          brush_precision=60,brush_intensity=90,brush_oiliness=55)
        results[name]=result.to_dict()
        paths.append((name,path))
    sheet=Image.new("RGB",(640,4*270),(248,247,244))
    d=ImageDraw.Draw(sheet)
    for i,(label,path) in enumerate(paths):
        xx=(i%2)*320;yy=(i//2)*270
        d.text((xx+7,yy+7),label,fill=(35,35,35))
        with Image.open(path) as im:
            sheet.paste(im,(xx,yy+25))
    sheet.save(dest/"comparison.png")
    (dest/"results.json").write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding="utf-8")
if __name__=="__main__":
    main()
