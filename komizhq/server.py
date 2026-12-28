"""Experimental server for rendering CCKMZ to PDF without a GUI.
HTTP is allowed only on loopback; publish through an authenticated HTTPS proxy.
"""
from dataclasses import dataclass,field
from http.server import BaseHTTPRequestHandler,HTTPServer
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.parse import urlsplit
import argparse, hmac, ipaddress, json, os
from pathlib import Path
from .core import current_project
from .package import MAX_ARCHIVE,package_bytes,project_from_bytes
from .export import pdf_bytes
from .canvas import int_value

MAX_RESPONSE=128*1024*1024
MAX_REMOTE_PIXELS=64_000_000

def _loopback(host):
    if host.lower()=="localhost":return True
    try:return ipaddress.ip_address(host).is_loopback
    except ValueError:return False

class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):raise ValueError("Redirect blocked")

@dataclass(frozen=True)
class WWWConnection:
    addr: str
    port: int
    conn_type: str
    pwd: str=field(repr=False)

    def __post_init__(self):
        if not isinstance(self.addr,str) or not self.addr or any(c in self.addr for c in "/?#@[] \t\n\r"):
            raise ValueError("addr must be a hostname or IP address, not a URL")
        int_value(self.port,"port",1,65535)
        if self.conn_type not in ("http","https"):raise ValueError("Use http or https")
        if self.conn_type=="http" and not _loopback(self.addr):
            raise ValueError("HTTP without TLS is allowed only on localhost")
        if not isinstance(self.pwd,str) or not 16<=len(self.pwd)<=2048 or any(not 33<=ord(c)<=126 for c in self.pwd):
            raise ValueError("Token must contain 16-2048 visible ASCII characters")

    @property
    def endpoint(self):
        host=f"[{self.addr}]" if ":" in self.addr else self.addr
        return f"{self.conn_type}://{host}:{self.port}"

    def _request(self,path,data=None):
        req=Request(self.endpoint+path,data=data,headers={"Authorization":"Bearer "+self.pwd,
                    "Content-Type":"application/vnd.komizhq.cckmz"})
        opener=build_opener(_NoRedirect())
        with opener.open(req,timeout=60) as r:
            out=r.read(MAX_RESPONSE+1)
            if len(out)>MAX_RESPONSE:raise ValueError("Response exceeds the limit")
            return out

    def ping(self):
        return json.loads(self._request("/health"))

    def render(self,project):
        raw=self._request("/v1/render",package_bytes(project))
        if not raw.startswith(b"%PDF-"):raise ValueError("Server did not return a PDF")
        return raw

def set_www_conn(addr,port,conn_type,pwd):
    conn=WWWConnection(addr,port,conn_type,pwd)
    current_project().connection=conn
    return conn

def render_remote(output_path,*,project=None):
    p=current_project() if project is None else project
    if p.connection is None:raise RuntimeError("Call set_www_conn first")
    dst=Path(output_path)
    if dst.suffix.lower()!=".pdf":raise ValueError("Use the .pdf extension")
    data=p.connection.render(p);dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(data)
    return dst

def make_server(host,port,token):
    if not _loopback(host):raise ValueError("Experimental server must listen on loopback")
    # Validate the token before startup (port 0 is allowed for tests).
    WWWConnection(host,port or 1,"http",token)
    class Handler(BaseHTTPRequestHandler):
        protocol_version="HTTP/1.0"
        def setup(self):
            super().setup();self.connection.settimeout(30)
        def log_message(self,format,*args):pass
        def _send(self,code,body,content_type="application/json"):
            self.send_response(code);self.send_header("Content-Type",content_type)
            self.send_header("Content-Length",str(len(body)));self.end_headers()
            self.wfile.write(body)
        def _error(self,code,msg):
            self._send(code,json.dumps({"error":msg}).encode())
        def _auth(self):
            supplied=self.headers.get("Authorization","")
            if not hmac.compare_digest(supplied.encode("utf-8"),("Bearer "+token).encode("utf-8")):
                self._error(401,"Unauthorized");return False
            return True
        def do_GET(self):
            if not self._auth():return
            if self.path!="/health":return self._error(404,"Not found")
            self._send(200,b'{"status":"ok","service":"komizhq","version":"0.3.1"}')
        def do_POST(self):
            if not self._auth():return
            if self.path!="/v1/render":return self._error(404,"Not found")
            if self.headers.get("Transfer-Encoding"):return self._error(400,"Transfer-Encoding unsupported")
            try:n=int(self.headers.get("Content-Length",""))
            except ValueError:return self._error(411,"Content-Length required")
            if not 0<n<=MAX_ARCHIVE:return self._error(413,"Invalid size")
            try:
                data=self.rfile.read(n)
                if len(data)!=n:raise ValueError("Incomplete")
                project=project_from_bytes(data)
                if sum(pg.width*pg.height for pg in project.pages)>MAX_REMOTE_PIXELS:
                    return self._error(413,"Project exceeds remote render budget")
                result=pdf_bytes(project)
                if len(result)>MAX_RESPONSE:return self._error(413,"PDF too large")
                self._send(200,result,"application/pdf")
            except (ValueError,TypeError,OSError,KeyError):self._error(400,"Invalid project")
    return HTTPServer((host,port),Handler)

def main(argv=None):
    p=argparse.ArgumentParser(description="KomizHQ server (local experimental)")
    p.add_argument("--host",default="127.0.0.1")
    p.add_argument("--port",type=int,default=8080)
    p.add_argument("--token-env",default="KOMIZHQ_TOKEN")
    a=p.parse_args(argv);token=os.environ.get(a.token_env)
    if not token:p.error(f"Set the environment variable {a.token_env}")
    with make_server(a.host,a.port,token) as server:
        print(f"KomizHQ listening on {a.host}:{server.server_port}",flush=True)
        try:server.serve_forever()
        except KeyboardInterrupt:pass
if __name__=="__main__":main()
