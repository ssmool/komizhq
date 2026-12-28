"""Complete example: python examples/create_comic.py photo.webp output_dir

Generate two approximately A5 pages at 300 dpi, a CCKMZ package, PDF, and SQLite database.
The titles and dialogue are original editorial examples only.
"""
from pathlib import Path
import sys
from PIL import Image
import komizhq as khq

def create_comic(source,out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    p=khq.set_start("comic",source)
    p.title="Rehearsal - The Door"
    # Approximate A5 dimensions in whole pixels at 300 dpi.
    W,H=1748,2480
    khq.set_canvas(W,H,"#F7F0DF",dpi=300)
    khq.add_caption("REHEARSAL",96,55,font_size=64,rgb="#8A472B")
    khq.add_caption("THE DOOR",96,140,font_size=118,rgb="#252222")
    khq.add_caption("A scene transformed into an illustration by KomizHQ.",100,295,font_size=36,rgb="#5D5149")
    # Run KABA on the photo; the API adds an editable layer.
    khq.cartoonize_image(source,out/"drawing.png",pos_x=90,pos_y=390,
                       width=1568,height=1790,fit="cover",
                       brush_precision=42,abstraction=95,palette_size=36,
                       contour_strength=90,brush_oiliness=12,sharpness=75)
    khq.add_panel(90,390,1568,1790,stroke="#2D2520",stroke_width=12)
    khq.add_caption("The first note was yet to come.",130,2030,font_size=38,rgb="#28201F",
                    background="#F7F0DF",padding=23,max_width=1350)
    khq.add_sign("asytrick",pos_x=100,pos_y=2260,font_size=35,rgb="#4B403A")
    khq.add_qrcode("https://github.com/ssmool/komizhq",1488,2228,size=172)
    khq.add_caption("01",100,2370,font_size=30,rgb="#8A472B")

    khq.add_page(W,H,"#F7F0DF",dpi=300)
    khq.add_caption("SOUND IN THE FRAME",96,55,font_size=78,rgb="#252222")
    khq.add_caption("From detail to panel.",100,165,font_size=35,rgb="#8A472B")
    with Image.open(out/"drawing.png") as im:
        w,h=im.size
        # Relative crops from an input illustration.
        a=im.crop((round(w*.12),round(h*.12),round(w*.83),round(h*.52)))
        b=im.crop((round(w*.20),round(h*.36),round(w*.85),round(h*.73)))
        khq.add_image(a,90,260,width=1568,height=975,fit="cover",name="crop 01")
        khq.add_panel(90,260,1568,975,stroke="#2D2520",stroke_width=12)
        khq.add_image(b,90,1275,width=1568,height=870,fit="cover",name="crop 02")
        khq.add_panel(90,1275,1568,870,stroke="#2D2520",stroke_width=12)
    khq.add_dialogue("The next chord starts here.",130,300,790,230,font_size=42)
    khq.add_caption("Music can also be told through images.",130,2000,font_size=36,
                     rgb="#28201F",background="#F7F0DF",padding=23,max_width=1400)
    khq.add_caption("02",100,2370,font_size=30,rgb="#8A472B")
    stages=khq.assembly_stage_lib(out/"pages")
    package=khq.save_package(out/"rehearsal.cckmz")
    pdf=khq.save_to_pdf(out/"rehearsal.pdf",bleed_mm=3)
    khq.set_db(out/"projects.sqlite3")
    pid=khq.save_project_db()
    restored=khq.load_project_db(pid,activate=False)
    assert len(restored.pages)==2
    print("PDF:",pdf,"CCKMZ:",package,"DB:",pid,"warnings:",khq.preflight())
    return p

if __name__=="__main__":
    if len(sys.argv)!=3:raise SystemExit("Usage: python examples/create_comic.py photo.webp output_dir")
    create_comic(sys.argv[1],sys.argv[2])
