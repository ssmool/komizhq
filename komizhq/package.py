"""CCKMZ v1. Versioned ZIP, editable PNG layers, and SHA-256 hashes.

Does not extract files, execute scripts, or load plugins or credentials.
"""
import hashlib, json, zipfile, os, tempfile
from io import BytesIO
from pathlib import Path
from PIL import Image
from .core import Project,current_project,use_project,MAX_PAGES
from .canvas import Page,Layer,dimensions,MAX_LAYERS

FORMAT="komizhq.cckmz"
VERSION=1
MAX_ARCHIVE=64*1024*1024
MAX_UNPACKED=128*1024*1024
MAX_IMAGE_BYTES=32*1024*1024
MAX_TOTAL_PIXELS=96_000_000
MAX_MANIFEST=2*1024*1024
PRIVATE_KEYS={"password","pwd","secret","token","api_key","authorization","access_token","refresh_token","output_path"}

def _sanitize(obj):
    if isinstance(obj,dict):
        return {str(k):_sanitize(v) for k,v in obj.items() if str(k).lower() not in PRIVATE_KEYS}
    if isinstance(obj,(list,tuple)):return [_sanitize(x) for x in obj]
    if obj is None or isinstance(obj,(str,bool,int,float)):return obj
    raise TypeError("Metadata must contain JSON values")

def _sha(b):return hashlib.sha256(b).hexdigest()

def package_bytes(project):
    if not project.pages:raise ValueError("Project has no pages")
    stream=BytesIO()
    asset_total=0;pixel_total=0
    manifest={"format":FORMAT,"version":VERSION,"project":{"id":project.id,"type":project.kind,
                 "title":project.title,"metadata":_sanitize(project.metadata),
                 "mask_notes":list(project.masks)},"pages":[]}
    with zipfile.ZipFile(stream,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=4) as z:
        for i,pg in enumerate(project.pages):
            entry={"width":pg.width,"height":pg.height,"dpi":pg.dpi,"rgb":list(pg.rgb),"name":pg.name,"layers":[]}
            for j,l in enumerate(pg.layers):
                pixel_total+=l.image.width*l.image.height
                if pixel_total>MAX_TOTAL_PIXELS:raise ValueError("Project exceeds 96 MP across layers")
                path=f"assets/p{i:03}_l{j:03}.png"
                buffer=BytesIO();l.image.save(buffer,format="PNG")
                raw=buffer.getvalue();asset_total+=len(raw)
                if len(raw)>MAX_IMAGE_BYTES or asset_total>MAX_UNPACKED:raise ValueError("Project exceeds the asset limit")
                z.writestr(path,raw)
                entry["layers"].append({"asset":path,"sha256":_sha(raw),"id":l.id,"name":l.name,
                     "kind":l.kind,"x":l.x,"y":l.y,"opacity":l.opacity,"visible":l.visible,
                     "properties":_sanitize(l.properties)})
            manifest["pages"].append(entry)
        raw=json.dumps(manifest,ensure_ascii=False,indent=2,allow_nan=False).encode("utf-8")
        if len(raw)>MAX_MANIFEST:raise ValueError("Manifest exceeds 2 MB")
        z.writestr("manifest.json",raw)
    result=stream.getvalue()
    if len(result)>MAX_ARCHIVE:raise ValueError("Package exceeds 64 MB")
    return result

def project_from_bytes(data):
    if len(data)>MAX_ARCHIVE:raise ValueError("Package exceeds 64 MB")
    try:
        with zipfile.ZipFile(BytesIO(data)) as z:
            infos=z.infolist()
            names=[i.filename for i in infos]
            if len(names)!=len(set(names)) or len(names)>MAX_PAGES*MAX_LAYERS+1:
                raise ValueError("Duplicate or excessive entries")
            if sum(i.file_size for i in infos)>MAX_UNPACKED+MAX_MANIFEST:raise ValueError("Package exceeds the uncompressed size limit")
            if "manifest.json" not in names or z.getinfo("manifest.json").file_size>MAX_MANIFEST:
                raise ValueError("Manifest missing or too large")
            m=json.loads(z.read("manifest.json"))
            if m["format"]!=FORMAT or m["version"]!=VERSION:
                raise ValueError("Unsupported CCKMZ format/version")
            meta=m["project"];pages=m["pages"]
            if not isinstance(pages,list) or not 1<=len(pages)<=MAX_PAGES:raise ValueError("Invalid number of pages")
            p=Project(meta["type"],meta["title"],metadata=_sanitize(meta["metadata"]),id=meta["id"])
            # Package plugins are annotations only; never activate them automatically.
            if meta.get("mask_notes"):p.metadata["package_mask_notes"]=_sanitize(meta["mask_notes"])
            expected={"manifest.json"};pixels=0
            for i,pd in enumerate(pages):
                page=p.add_page(pd["width"],pd["height"],pd["rgb"],pd["dpi"],pd["name"])
                if not isinstance(pd["layers"],list) or len(pd["layers"])>MAX_LAYERS:raise ValueError("Invalid layers")
                for j,ld in enumerate(pd["layers"]):
                    expected_path=f"assets/p{i:03}_l{j:03}.png"
                    if ld["asset"]!=expected_path or expected_path not in names:raise ValueError("Invalid asset reference")
                    expected.add(expected_path)
                    info=z.getinfo(expected_path)
                    if info.file_size>MAX_IMAGE_BYTES:raise ValueError("Asset exceeds 32 MB")
                    raw=z.read(expected_path)
                    if _sha(raw)!=ld["sha256"]:raise ValueError("Asset integrity check failed")
                    with Image.open(BytesIO(raw)) as image:
                        if image.format!="PNG":raise ValueError("Only PNG is accepted")
                        dimensions(*image.size);pixels+=image.width*image.height
                        if pixels>MAX_TOTAL_PIXELS:raise ValueError("Project exceeds 96 MP across layers")
                        layer=Layer(image.convert("RGBA"),ld["x"],ld["y"],ld["name"],ld["kind"],
                                    ld["opacity"],ld["visible"],_sanitize(ld["properties"]),ld["id"])
                    page.add(layer)
            if set(names)!=expected:raise ValueError("Unexpected entries in the package")
            p.select_page(0)
            return p
    except (zipfile.BadZipFile,KeyError,TypeError,AttributeError,UnicodeError,Image.DecompressionBombError) as exc:
        raise ValueError("Invalid CCKMZ") from exc

def save_package(output_path,*,project=None):
    p=current_project() if project is None else project
    dest=Path(output_path)
    if dest.suffix.lower()!=".cckmz":raise ValueError("Use the .cckmz extension")
    data=package_bytes(p)
    dest.parent.mkdir(parents=True,exist_ok=True)
    # Atomic write alongside the destination.
    fd,temp=tempfile.mkstemp(prefix=".cckmz-",dir=dest.parent)
    try:
        with os.fdopen(fd,"wb") as f:f.write(data)
        os.replace(temp,dest)
    finally:
        if os.path.exists(temp):os.unlink(temp)
    return dest

def open_package(path,*,activate=False):
    path=Path(path)
    if path.stat().st_size>MAX_ARCHIVE:raise ValueError("Package exceeds 64 MB")
    p=project_from_bytes(path.read_bytes())
    return use_project(p) if activate else p
