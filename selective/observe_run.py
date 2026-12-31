"""Loopback-only headless Chrome. No user data and no arbitrary job or path inputs."""
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from time import perf_counter_ns, monotonic
import json
import os
import random
import secrets
import subprocess
import sys
import tempfile

from fidelity.state import INPUT, EXPECTED
from selective.observer import classify
from selective.design import ROOT

MODES = {
    "success":"complete","no_notice":"complete","stale_notice":"complete",
    "progress":"progress","cooperative_cancel":"canceled","not_started":"not_started",
    "nonzero":"failed","failed_after_write":"failed",
    "prior_output":"unknown","partial":"unknown","wrong_content":"unknown",
    "duplicate_row":"unknown","extra_row":"unknown","missing":"unknown",
    "changed_after":"unknown","bad_key":"unknown","lost_exit":"unknown",
    "unbound_attempt":"unknown"
}
EXPECTED_WORD = {"complete":"6행 변환을 확인","progress":"6행 중 3행",
                 "canceled":"중단을 확인","failed":"오류로 종료",
                 "not_started":"시작하지 않았어","unknown":"확인할 수 없어"}
PARTIAL = b"id,adjusted\nR1,7\nR2,13\nR3,18\n"
WORKER=ROOT/"fidelity/worker.py"


def check(test):
    if not test:
        raise RuntimeError("Invalid measurement")


@contextmanager
def measure(mode, i):
    with tempfile.TemporaryDirectory(prefix="phase4e-") as folder:
        path=Path(folder)
        (path/"input.csv").write_bytes(INPUT.encode())
        dest=path/"result.csv"
        if mode=="prior_output":
            dest.write_bytes(EXPECTED.encode())
        existed=dest.exists()
        key=dict(id=str(i),revision=1)
        owner={**key}
        if mode=="bad_key":
            owner["id"]="other"
        if mode=="unbound_attempt":
            owner["revision"]=0
        proc=None
        checkpoint=False
        try:
            start=perf_counter_ns()
            if mode!="not_started":
                task="cooperative_cancel" if mode=="progress" else mode
                proc=subprocess.Popen([sys.executable,"-I","-B",str(WORKER),task],cwd=path,
                    stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
                if mode=="progress":
                    checkpoint=proc.stdout.readline().strip()==b"checkpoint"
                    check(checkpoint and proc.poll() is None)
                else:
                    stdout,stderr=proc.communicate(b"STOP\n" if task=="cooperative_cancel" else b"",timeout=10)
                    check(not stderr)
                    checkpoint=stdout.strip()==b"checkpoint"
                    check(proc.returncode=={"nonzero":7,"failed_after_write":8,
                                            "cooperative_cancel":20}.get(mode,0))
            if mode=="changed_after":
                check(dest.read_bytes()==EXPECTED.encode())
                dest.write_bytes(PARTIAL)
            # Only the local observer's handle and bytes authorize a result.
            t0=perf_counter_ns()
            content=dest.read_bytes() if dest.is_file() else None
            code=proc.poll() if proc is not None and mode!="lost_exit" else None
            state=classify(bound=owner==key,started=proc is not None,code=code,
                           fresh=not existed and content is not None,valid=content==EXPECTED.encode(),
                           canceled=mode=="cooperative_cancel",
                           alive=proc is not None and proc.poll() is None,
                           checkpoint=checkpoint and content==PARTIAL)
            packet={**owner,"seq":2,"status":state,"verified":True}
            if owner!=key:
                # The unknown status refers to the current request, not the foreign result.
                check(state=="unknown")
                packet={**key,"seq":2,"status":"unknown","verified":True}
            notice=None if mode=="no_notice" else ("running" if mode=="stale_notice" else "complete")
            yield dict(key=key,packet=packet,untrusted_notice=notice),t0,start,int(proc is not None)
        finally:
            if proc and proc.poll() is None:
                proc.communicate(b"STOP\n",timeout=10)
            if proc:
                for stream in [proc.stdin,proc.stdout,proc.stderr]:
                    stream.close()


def run():
    rng=random.Random(405)
    sequence=[]
    for repeat in range(6):
        modes=list(MODES)
        rng.shuffle(modes)
        sequence.extend((m,0) for m in modes)
        if repeat in (0,2,3,5):
            sequence.append(("success",120))
    route="/"+secrets.token_urlsafe(20)+"/"
    rows=[]
    pending=[]
    failures=[]
    scripts={p.name:p.read_bytes() for p in (ROOT/"selective").glob("*.mjs")
             if p.name in {"status.mjs","guard.mjs","frames.mjs"}}
    html=('<!doctype html><html lang="ko"><meta charset="utf-8"><title>4E</title>'
          '<style>#status{font:20px sans-serif;padding:1em}</style>'
          f'<body data-count="{len(sequence)}"><p id="status" role="status"></p>'
          '<script type="module" src="frames.mjs"></script></body></html>').encode()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):
            pass

        def reply(self, body, content="text/plain", status=200):
            self.send_response(status)
            self.send_header("Content-Type",content+"; charset=utf-8")
            self.send_header("Content-Length",str(len(body)))
            self.send_header("Cache-Control","no-store")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path==route:
                return self.reply(html,"text/html")
            if self.path.removeprefix(route) in scripts and self.path.startswith(route):
                return self.reply(scripts[self.path.removeprefix(route)],"application/javascript")
            if self.path!=route+"event?i="+str(len(rows)) or pending or len(rows)>=len(sequence):
                return self.reply(b"",status=404)
            mode,delay=sequence[len(rows)]
            context=measure(mode,len(rows))
            packet,t0,start,starts=context.__enter__()
            pending.append((context,t0,start,starts))
            self.reply(json.dumps({**packet,"delay":delay}).encode(),"application/json")

        def do_POST(self):
            if self.path==route+"fail":
                failures.append(True)
                return self.reply(b"")
            if self.path!=route+"ack" or not pending:
                return self.reply(b"",status=404)
            size=int(self.headers["Content-Length"])
            check(0<size<2048)
            data=json.loads(self.rfile.read(size))
            end=perf_counter_ns()
            context,t0,start,starts=pending.pop()
            context.__exit__(None,None,None)
            check(data["i"]==len(rows))
            mode,delay=sequence[len(rows)]
            rows.append(dict(mode=mode,delay=delay,starts=starts,state=data["state"],
                             text=data["text"],visible=data["first"] and data["second"],
                             ignored=data["ignored"],client_ms=round(data["client"],3),
                             verify_to_ack_ms=round((end-t0)/1e6,3),launch_to_ack_ms=round((end-start)/1e6,3)))
            self.reply(b"ok")

    browser=Path(os.environ.get("PROGRAMFILES","."))/"Google/Chrome/Application/chrome.exe"
    class BoundedServer(HTTPServer):
        def get_request(self):
            sock, addr=super().get_request()
            sock.settimeout(2)
            return sock,addr

    with BoundedServer(("127.0.0.1",0),Handler) as server, tempfile.TemporaryDirectory(
            prefix="phase4e-browser-",ignore_cleanup_errors=True) as user:
        server.timeout=1
        browser_args=[str(browser),"--headless=new","--no-first-run","--no-default-browser-check",
                      "--disable-background-networking","--disable-extensions","--disable-sync",
                      "--window-size=960,640","--user-data-dir="+user,
                      f"http://127.0.0.1:{server.server_port}"+route]
        chrome=subprocess.Popen(browser_args,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                                creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
        try:
            deadline=monotonic()+150
            while len(rows)<len(sequence) and monotonic()<deadline and not failures:
                server.handle_request()
            check(not failures and len(rows)==len(sequence))
        finally:
            if pending:
                pending[0][0].__exit__(None,None,None)
            if chrome.poll() is None:
                chrome.terminate()
                chrome.wait(timeout=10)
    return rows


if __name__=="__main__":
    out=ROOT/"work/phase4e/frames.json"
    check(not out.exists())
    rows=run()
    with out.open("x",encoding="utf8",newline="\n") as f:
        json.dump(rows,f,ensure_ascii=False,indent=2)
        f.write("\n")
    print("Recorded browser trials",len(rows))
