"""Loopback-only UI for the local evidence engine (no telemetry or external requests)."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib.resources import files
from urllib.parse import urlparse
import argparse
import json
from .engine import review
from .cli import markdown

MAX_BODY=2*1024*1024
BASE=files("suarte_provenance").joinpath("static")
class Handler(BaseHTTPRequestHandler):
    def send(self,status,data,content_type):
        self.send_response(status)
        self.send_header("Content-Type",content_type)
        self.send_header("Content-Length",str(len(data)))
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Content-Security-Policy","default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; connect-src 'self'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers();self.wfile.write(data)
    def json(self,status,obj):
        self.send(status,json.dumps(obj,ensure_ascii=False).encode(),"application/json; charset=utf-8")
    def do_GET(self):
        path=urlparse(self.path).path
        if path=="/":
            self.send(200,BASE.joinpath("index.html").read_bytes(),"text/html; charset=utf-8")
        elif path=="/example.json":
            self.send(200,BASE.joinpath("synthetic.json").read_bytes(),"application/json; charset=utf-8")
        else:
            self.json(404,{"error":"Not found"})
    def do_POST(self):
        if self.path!="/review":
            self.json(404,{"error":"Not found"});return
        origin=self.headers.get("Origin")
        if origin is not None and origin not in {f"http://127.0.0.1:{self.server.server_port}",f"http://localhost:{self.server.server_port}"}:
            self.json(403,{"error":"Cross-origin request rejected"});return
        if self.headers.get("Content-Type","").split(";")[0]!="application/json":
            self.json(415,{"error":"Expected application/json"});return
        try:
            n=int(self.headers.get("Content-Length","0"))
            if not 0 < n <= MAX_BODY:
                self.json(413,{"error":"Dossier is empty or exceeds 2 MiB"});return
            body=json.loads(self.rfile.read(n))
            if not isinstance(body,dict):
                raise ValueError("Request body must be an object")
            doc=body["document"]
            if len(doc.get("records",[]))>100:
                raise ValueError("Web workspace supports up to 100 records per review")
            result=review(doc,float(body.get("tolerance_mm",2)))
            self.json(200,{"report":result,"markdown":markdown(result)})
        except (ValueError,TypeError,KeyError,AttributeError,OverflowError) as err:
            self.json(400,{"error":str(err)})
    def log_message(self,fmt,*args):
        # Do not log dossier contents or user activity.
        return

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--port",type=int,default=8765)
    args=p.parse_args(argv)
    with ThreadingHTTPServer(("127.0.0.1",args.port),Handler) as server:
        print(f"SUARTE Provenance: http://127.0.0.1:{server.server_port} (Ctrl+C to stop)",flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
if __name__=="__main__":
    main()
