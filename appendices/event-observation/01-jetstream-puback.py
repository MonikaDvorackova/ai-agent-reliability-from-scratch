"""An isolated synthetic JetStream delivery, not a Core integration test."""
import argparse,asyncio,json,socket,sqlite3,subprocess,tempfile,time
from contextlib import closing
from pathlib import Path
import nats
from nats.js.api import RetentionPolicy,StorageType,StreamConfig

def readback(path):
    with closing(sqlite3.connect(path.as_uri()+"?mode=ro",uri=True)) as db:
        return db.execute("SELECT status FROM ticket WHERE id=1").fetchone()[0]
async def run_case(nc,work,idx,apply):
    stream,subject=f"TEST{idx}",f"test.ticket.{idx}"
    js=nc.jetstream(timeout=5)
    path=work/f"ticket{idx}.sqlite"
    with closing(sqlite3.connect(path)) as db,db:
        db.execute("CREATE TABLE ticket (id INTEGER PRIMARY KEY, status TEXT)")
        db.execute("INSERT INTO ticket VALUES (1,'open')")
    await js.add_stream(StreamConfig(name=stream,subjects=[subject],retention=RetentionPolicy.LIMITS,storage=StorageType.MEMORY))
    pub=await js.publish(subject,b'{"id":1,"status":"closed"}')
    assert pub.stream==stream and pub.seq==1 and readback(path)=="open"
    reader=await js.pull_subscribe(subject,durable="local-reader",stream=stream)
    [msg]=await reader.fetch(batch=1,timeout=5)
    assert json.loads(msg.data)=={"id":1,"status":"closed"}
    if apply:
        with closing(sqlite3.connect(path)) as db,db: db.execute("UPDATE ticket SET status='closed' WHERE id=1")
    await msg.ack_sync(timeout=5)
    observed=readback(path)
    assert observed==("closed" if apply else "open")
    return {"case":"commit" if apply else "no-op","puback":True,"consumer_ack":True,
            "state_after_puback_before_consumer":"open","observed_after_ack":observed}
async def cases(port,work):
    nc=await nats.connect(f"nats://127.0.0.1:{port}",connect_timeout=3,allow_reconnect=False)
    try: print(json.dumps([await run_case(nc,work,idx,ap) for idx,ap in enumerate((False,True),1)],indent=2))
    finally: await nc.close()
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--server",required=True)
    opt=parser.parse_args()
    with tempfile.TemporaryDirectory() as d:
        work=Path(d)
        with socket.socket() as sock:
            sock.bind(("127.0.0.1",0)); port=sock.getsockname()[1]
        with open(work/"nats.log","wb") as log:
            srv=subprocess.Popen([opt.server,"-js","-a","127.0.0.1","-p",str(port),"-sd",str(work/"store")],stdout=log,stderr=log)
            try:
                for _ in range(50):
                    if srv.poll() is not None: raise RuntimeError("local server could not start")
                    try:
                        with socket.create_connection(("127.0.0.1",port),timeout=.2): break
                    except OSError: time.sleep(.05)
                else: raise RuntimeError("local server did not start")
                asyncio.run(cases(port,work))
            finally:
                srv.terminate()
                try: srv.wait(timeout=5)
                except subprocess.TimeoutExpired: srv.kill(); srv.wait()
if __name__=="__main__": main()
