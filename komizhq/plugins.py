"""Existing plugin SDK plus explicit installation of trusted wheels.

A Python wheel that runs later can access the entire process.
Never download or install code automatically. Does not accept .py, ZIP, sdist,
or scripts. SHA-256 is required for HTTPS downloads.
"""
import hashlib, re, shutil, subprocess, sys, tempfile
from pathlib import Path
from urllib.parse import urlsplit,unquote
from urllib.request import Request,urlopen,build_opener,HTTPRedirectHandler
from .core import current_project

MAX_WHEEL=32*1024*1024
WHEEL_NAME=re.compile(r"^[A-Za-z0-9_.+-]+\.whl$")

class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        raise ValueError("Plugin redirects are not allowed")

def add_plugin(item,type="brush_mask",*,name=None):
    """Activate a built-in, installed, or callable mask in the session."""
    if type not in ("brush_mask","mask"):raise ValueError("Supported type: brush_mask")
    p=current_project()
    if callable(item):
        if not name:raise ValueError("Provide name for a callable")
        p.registry.register(name,item);item=name
    if not isinstance(item,str):raise TypeError("Plugin must be a name or callable")
    if item not in p.registry.names():
        p.registry.load_installed(item)
    if item not in p.masks:p.masks.append(item)
    return item

def remove_plugin(name):
    p=current_project()
    if name in p.masks:p.masks.remove(name)

def install_plugin(url,*,sha256=None,trusted=False):
    """Install an explicitly trusted local or HTTPS wheel using pip --no-deps.

    For HTTPS, a known SHA-256 digest is required. Installation does not activate
    the plugin; use add_plugin afterward. Additional dependencies must be reviewed
    and installed separately.
    """
    if trusted is not True:raise PermissionError("Review the wheel source and confirm trusted=True")
    raw=str(url);parsed=urlsplit(raw)
    remote=parsed.scheme=="https"
    if parsed.scheme and not remote and not Path(raw).is_file():
        raise ValueError("Only a local or HTTPS .whl file is supported")
    if remote and (not parsed.hostname or parsed.username or parsed.password):
        raise ValueError("Invalid URL")
    name=unquote(parsed.path.rsplit("/",1)[-1]) if remote else Path(raw).name
    if not WHEEL_NAME.fullmatch(name):raise ValueError("Expected a .whl filename")
    if remote and (not isinstance(sha256,str) or not re.fullmatch(r"[a-fA-F0-9]{64}",sha256)):
        raise ValueError("SHA-256 is required for a remote wheel")
    if sha256 is not None and (not isinstance(sha256,str) or not re.fullmatch(r"[a-fA-F0-9]{64}",sha256)):
        raise ValueError("Invalid SHA-256")
    with tempfile.TemporaryDirectory(prefix="komizhq-plugin-") as tmp:
        dest=Path(tmp)/name
        if remote:
            opener=build_opener(_NoRedirect())
            with opener.open(Request(raw,headers={"User-Agent":"KomizHQ/0.3"}),timeout=20) as response:
                b=response.read(MAX_WHEEL+1)
        else:
            src=Path(raw)
            if src.stat().st_size>MAX_WHEEL:raise ValueError("Wheel exceeds 32 MB")
            b=src.read_bytes()
        if len(b)>MAX_WHEEL:raise ValueError("Wheel exceeds 32 MB")
        digest=hashlib.sha256(b).hexdigest()
        if sha256 is not None and digest!=sha256.lower():raise ValueError("SHA-256 mismatch")
        dest.write_bytes(b)
        subprocess.run([sys.executable,"-m","pip","--disable-pip-version-check","install","--no-index","--no-deps",str(dest)],check=True)
    return {"wheel":name,"sha256":digest,"installed":True}
