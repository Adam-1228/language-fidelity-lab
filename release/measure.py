"""Single-flight loopback experiment. The page never receives test labels or target strings."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Event
from time import perf_counter_ns, sleep
import json
import os
import secrets
import subprocess
import tempfile

from release.cases import ROOT, plan, fixture, require


def encoded(obj):
    return json.dumps(obj,ensure_ascii=False,separators=(',',':')).encode()


class Store:
    """Local indexed test records, prepared before timing. OS caching is allowed."""
    def __init__(self,folder,name):
        self.path=folder/name
        self.offsets=[]
        self.writer=self.path.open("xb")

    def append(self,record):
        self.offsets.append(self.writer.tell())
        self.writer.write(encoded(record)+b'\n')

    def read(self,i):
        with self.path.open("rb") as f:
            f.seek(self.offsets[i])
            return json.loads(f.readline())


def measure(entries,directory):
    stores=[Store(directory,n) for n in ['raw','pins','primary','journal']]
    for i,(mode,item) in enumerate(entries):
        for store,obj in zip(stores,fixture(i,mode,item),strict=True):
            store.append(obj)
    for store in stores:
        store.writer.close()
    raw,pins,primary,journal=stores
    route='/'+secrets.token_urlsafe(18)+'/'
    html=('<!doctype html><html lang="ko"><meta charset="utf-8"><title>4G</title>'
          '<style>#status{font:20px sans-serif;padding:24px}</style>'
          f'<body data-n="{len(entries)}"><p role="status" id="status"></p>'
          '<script type="module" src="release/monitor.mjs"></script></body></html>').encode()
    scripts={route+k:(ROOT/k).read_bytes() for k in
             ['release/monitor.mjs','release/gate.mjs','precision/guard.mjs']}
    results=[]
    pending=[]
    failed=[]
    done=Event()

    class Handler(BaseHTTPRequestHandler):
        protocol_version='HTTP/1.1'
        disable_nagle_algorithm=True

        def handle(self):
            try:
                super().handle()
            except ConnectionResetError:
                if not done.is_set():
                    raise

        def log_message(self,*args):
            pass

        def reply(self,body=b'',mime='application/json',code=200):
            self.send_response(code)
            self.send_header('Content-Type',mime+'; charset=utf-8')
            self.send_header('Content-Length',str(len(body)))
            self.send_header('Cache-Control','no-store')
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            i=len(results)
            if self.path==route:
                return self.reply(html,'text/html')
            if self.path in scripts:
                return self.reply(scripts[self.path],'text/javascript')
            if i<len(entries) and self.path==route+f'trial?i={i}' and not pending:
                pending.append(perf_counter_ns())
                req=raw.read(i)
                req.update(anchor=pins.read(i),primary=primary.read(i))
                return self.reply(encoded(req))
            if self.path==route+f'journal?i={i}' and pending:
                if entries[i][0]=='slow':
                    sleep(.120)
                return self.reply(encoded(journal.read(i)))
            self.reply(code=404)

        def do_POST(self):
            n=int(self.headers.get('Content-Length','0'))
            if self.path==route+'fail':
                failed.append(len(results))
                self.reply()
                done.set()
                return
            if self.path!=route+'ack' or not pending or not 0<n<=8192:
                return self.reply(code=400)
            body=self.rfile.read(n)
            end=perf_counter_ns()
            r=json.loads(body)
            i=len(results)
            require(r['i']==i,'sequence')
            r['elapsed_us']=(end-pending.pop()+999)//1000
            for name in ['filter','verify','ui']:
                r[name]=round(r[name]*1000)
            results.append(r)
            self.reply()
            if len(results)==len(entries):
                done.set()
            elif len(results)%750==0:
                print('recorded',len(results),flush=True)

    chrome=Path(os.environ['ProgramFiles'])/'Google/Chrome/Application/chrome.exe'
    with ThreadingHTTPServer(('127.0.0.1',0),Handler) as server:
        server.timeout=.5
        args=[str(chrome),'--headless=new','--no-first-run','--no-default-browser-check',
              '--disable-background-networking','--disable-extensions','--disable-sync',
              '--window-size=960,640','--user-data-dir='+str(directory/'profile'),
              f'http://127.0.0.1:{server.server_port}'+route]
        child=subprocess.Popen(args,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                               creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            start=perf_counter_ns()
            while not done.is_set() and (perf_counter_ns()-start)<360_000_000_000:
                server.handle_request()
            require(not failed and len(results)==len(entries),f'recorded {len(results)} / {len(entries)}')
        finally:
            done.set()
            if child.poll() is None:
                child.terminate()
                child.wait(timeout=10)
    return results


def run(entries):
    with tempfile.TemporaryDirectory(prefix='gate-4g-',ignore_cleanup_errors=True) as tmp:
        return measure(entries,Path(tmp))


if __name__=='__main__':
    from release.audit import integrity
    integrity()
    out=ROOT/'work/phase4g/raw.json'
    require(not out.exists(),'do not overwrite')
    rows=run(plan())
    with out.open('xb') as f:
        f.write(encoded(rows)+b'\n')
    print('Saved browser trials',len(rows))
