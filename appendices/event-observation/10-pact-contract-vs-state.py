"""Loopback contracts plus separate readback on two synthetic providers."""
import json,sqlite3,tempfile,threading,urllib.request
from contextlib import closing,contextmanager
import os
os.environ["PACT_DO_NOT_TRACK"] = "true"
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from pact import Pact,Verifier

STATES=("changed","unchanged","unknown")
def fetch(base, state):
    req=urllib.request.Request(base+"/outcomes/"+state,method="POST")
    with urllib.request.urlopen(req,timeout=5) as res: return res.status,json.load(res)
@contextmanager
def provider(dbpath, do_write):
    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            state=self.path.removeprefix("/outcomes/")
            if state not in STATES: self.send_error(404); return
            if state=="changed" and do_write:
                with closing(sqlite3.connect(dbpath)) as db,db: db.execute("UPDATE target SET value=1")
            data=json.dumps({"effect":state}).encode()
            self.send_response(202)
            self.send_header("Content-Type","application/json")
            self.send_header("Content-Length",str(len(data)))
            self.end_headers(); self.wfile.write(data)
        def log_message(self,*args): pass
    with ThreadingHTTPServer(("127.0.0.1",0),Handler) as server:
        t=threading.Thread(target=server.serve_forever,daemon=True); t.start()
        try: yield f"http://127.0.0.1:{server.server_port}"
        finally: server.shutdown();t.join()

def main():
    p=Pact("synthetic-agent","synthetic-tool")
    for state in STATES:
        (p.upon_receiving(f"an operation reporting {state}").with_request("POST","/outcomes/"+state)
        .will_respond_with(202).with_body(json.dumps({"effect":state}),"application/json"))
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)
        with p.serve(addr="127.0.0.1") as mock:
            for state in STATES:
                assert fetch(str(mock.url).rstrip("/"),state)==(202,{"effect":state})
        p.write_file(d); [contract]=path.glob("*.json")
        out=[]
        for i, writes in enumerate([False,True]):
            dbpath=path/f"sample{i}.sqlite"
            with closing(sqlite3.connect(dbpath)) as db,db:
                db.execute("CREATE TABLE target(value INTEGER NOT NULL)")
                db.execute("INSERT INTO target VALUES (0)")
            with provider(dbpath,writes) as url:
                Verifier("synthetic-tool",host="127.0.0.1").add_transport(url=url).add_source(contract).verify()
            with closing(sqlite3.connect(dbpath.as_uri()+"?mode=ro",uri=True)) as db:
                persisted=db.execute("SELECT value FROM target").fetchone()[0]
            out.append({"contract":"passed all three outcomes","observed_change":bool(persisted)})
        assert [x["observed_change"] for x in out]==[False,True]
        print(json.dumps(out,indent=2))
if __name__=="__main__": main()
