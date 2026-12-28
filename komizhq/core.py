"""Explicit project and context-isolated procedural session."""
from dataclasses import dataclass, field
from contextvars import ContextVar
from pathlib import Path
from typing import Any
from uuid import uuid4
import json
from .brush import MaskRegistry
from .canvas import Page, int_value

MAX_PAGES=64

@dataclass
class Project:
    kind: str="comic"
    title: str="Untitled"
    metadata: dict=field(default_factory=dict)
    source_image: Any=field(default=None,repr=False)
    pages: list[Page]=field(default_factory=list)
    active_page: int=0
    id: str=field(default_factory=lambda:uuid4().hex)
    registry: MaskRegistry=field(default_factory=MaskRegistry,repr=False)
    masks: list[str]=field(default_factory=list)
    db: Any=field(default=None,repr=False)
    connection: Any=field(default=None,repr=False)

    def __post_init__(self):
        if not isinstance(self.kind,str) or not self.kind.strip() or len(self.kind)>100:
            raise ValueError("type must be a non-empty string")
        if not isinstance(self.title,str) or not self.title.strip() or len(self.title)>500:
            raise ValueError("title must be a non-empty string")
        if not isinstance(self.metadata,dict):raise ValueError("metadata must be a dictionary")
        if not isinstance(self.id,str) or len(self.id)!=32 or any(c not in "0123456789abcdef" for c in self.id):
            raise ValueError("Invalid project ID")

    @property
    def page(self):
        if not self.pages:
            raise RuntimeError("Call set_canvas before creating layers")
        return self.pages[self.active_page]

    def add_page(self,width,height,rgb=(255,255,255),dpi=300,name=None):
        if len(self.pages)>=MAX_PAGES:raise ValueError("Limit of 64 pages per project")
        page=Page(width,height,rgb,dpi,name=name or f"page_{len(self.pages)+1:03}")
        self.pages.append(page);self.active_page=len(self.pages)-1
        return page

    def select_page(self,index):
        self.active_page=int_value(index,"index",0,len(self.pages)-1)
        return self.page

_CURRENT=ContextVar("komizhq_project",default=None)

def current_project(required=True):
    p=_CURRENT.get()
    if p is None and required:raise RuntimeError("Call set_start first")
    return p

def use_project(project):
    if not isinstance(project,Project):raise TypeError("Expected a Project")
    _CURRENT.set(project)
    return project

def reset_project():
    _CURRENT.set(None)

def set_start(type="comic",source=None):
    """Start a session. source: local photo, local JSON, dict, or .cckmz project."""
    if isinstance(source,(str,Path)) and Path(source).suffix.lower()==".cckmz":
        from .package import open_package
        return use_project(open_package(source))
    title="Untitled"
    data={}
    kind=type
    image=None
    if isinstance(source,dict):
        data=dict(source)
    elif isinstance(source,(str,Path)):
        p=Path(source)
        if not p.is_file():raise FileNotFoundError(p)
        if p.suffix.lower()==".json":
            if p.stat().st_size>1_000_000:raise ValueError("Source JSON exceeds 1 MB")
            data=json.loads(p.read_text(encoding="utf-8"))
            if not isinstance(data,dict):raise ValueError("Source JSON must be an object")
        else:
            from .canvas import load_image
            image=load_image(p)
            title=p.stem
    elif source is not None:
        from .canvas import load_image
        image=load_image(source)
    if "title" in data:title=data["title"]
    return use_project(Project(kind,title,metadata=data,source_image=image))

def set_canvas(pos_x,pos_y,rgb=(255,255,255),*,dpi=300):
    """Set the initial canvas dimensions or resize an empty page.
    For subsequent pages, use add_page to avoid accidental data loss.
    """
    p=current_project()
    if not p.pages:return p.add_page(pos_x,pos_y,rgb,dpi)
    if p.page.layers:
        raise ValueError("Canvas contains layers; use add_page for another page")
    page=Page(pos_x,pos_y,rgb,dpi,name=p.page.name)
    p.pages[p.active_page]=page
    return page

def add_page(width,height,rgb=(255,255,255),*,dpi=300,name=None):
    return current_project().add_page(width,height,rgb,dpi,name)

def select_page(index):
    return current_project().select_page(index)
