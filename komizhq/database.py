"""Local SQLite storage for CCKMZ projects with hash verification."""
import hashlib, sqlite3
from contextlib import contextmanager
from pathlib import Path
from .core import current_project,use_project
from .package import package_bytes, project_from_bytes, MAX_ARCHIVE

class ProjectStore:
    def __init__(self,db_name):
        if str(db_name)==":memory:":raise ValueError("Specify a SQLite file path")
        self.path=Path(db_name).expanduser()
        if "://" in str(db_name):raise ValueError("This version supports local SQLite, not database URLs")
        self.path.parent.mkdir(parents=True,exist_ok=True)
        with self._connect() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS komizhq_projects (
              id TEXT PRIMARY KEY, title TEXT NOT NULL, package BLOB NOT NULL,
              sha256 TEXT NOT NULL, updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )""")

    @contextmanager
    def _connect(self):
        db=sqlite3.connect(self.path,timeout=10)
        try:
            with db:
                yield db
        finally:
            db.close()

    def save(self,project):
        raw=package_bytes(project);digest=hashlib.sha256(raw).hexdigest()
        with self._connect() as db:
            db.execute("""INSERT INTO komizhq_projects(id,title,package,sha256)
                         VALUES(?,?,?,?) ON CONFLICT(id) DO UPDATE SET
                         title=excluded.title,package=excluded.package,sha256=excluded.sha256,
                         updated_at=CURRENT_TIMESTAMP""",(project.id,project.title,raw,digest))
        return project.id

    def load(self,project_id):
        with self._connect() as db:
            row=db.execute("SELECT package,sha256 FROM komizhq_projects WHERE id=? AND length(package)<=?",
                           (project_id,MAX_ARCHIVE)).fetchone()
        if row is None:raise KeyError("Project not found")
        raw,digest=row
        if hashlib.sha256(raw).hexdigest()!=digest:raise ValueError("SQLite project integrity check failed")
        p=project_from_bytes(raw);p.db=self
        return p

    def list(self):
        with self._connect() as db:
            return [{"id":r[0],"title":r[1],"updated_at":r[2]} for r in
                    db.execute("SELECT id,title,updated_at FROM komizhq_projects ORDER BY updated_at DESC,id")]

def set_db(db_name):
    p=current_project()
    p.db=ProjectStore(db_name)
    return p.db

def save_project_db(*,project=None):
    p=current_project() if project is None else project
    if p.db is None:raise RuntimeError("Call set_db first")
    return p.db.save(p)

def load_project_db(project_id,*,store=None,activate=True):
    if store is None:store=current_project().db
    if store is None:raise RuntimeError("Call set_db first")
    p=store.load(project_id)
    return use_project(p) if activate else p
