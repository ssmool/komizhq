"""Independent page assembly and stage reports."""
from dataclasses import dataclass,field
from pathlib import Path
from PIL import Image
from .core import current_project

@dataclass
class AssemblyResult:
    pages: tuple[Image.Image,...]=field(repr=False)
    manifest: list[dict]=field(default_factory=list)
    output_paths: tuple[str,...]=()

def assembly_stage_lib(output_dir=None,*,project=None):
    p=current_project() if project is None else project
    if not p.pages:raise ValueError("Project has no pages")
    # Avoid materializing too many pages at once.
    if sum(pg.width*pg.height for pg in p.pages)>64_000_000:
        raise ValueError("Simultaneous assembly exceeds 64 MP; use save_to_pdf to export page by page")
    images=tuple(pg.render() for pg in p.pages)
    manifest=[{"page":i+1,"width":pg.width,"height":pg.height,"dpi":pg.dpi,
            "layers":[{"id":l.id,"name":l.name,"kind":l.kind,"x":l.x,"y":l.y,
                       "visible":l.visible,"opacity":l.opacity} for l in pg.layers]}
            for i,pg in enumerate(p.pages)]
    paths=[]
    if output_dir is not None:
        dest=Path(output_dir);dest.mkdir(parents=True,exist_ok=True)
        for i,(im,pg) in enumerate(zip(images,p.pages),1):
            out=dest/f"page_{i:03}.png";im.save(out,dpi=(pg.dpi,pg.dpi));paths.append(str(out))
    return AssemblyResult(images,manifest,tuple(paths))
