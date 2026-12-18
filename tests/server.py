import http.server,json,urllib.parse,os,sys,threading
ROOT=sys.argv[1];STORE={};LOCK=threading.Lock()
class H(http.server.SimpleHTTPRequestHandler):
  def __init__(s,*a,**k):super().__init__(*a,directory=ROOT,**k)
  def log_message(s,*a):pass
  def _j(s,o,code=200):
    b=json.dumps(o).encode();s.send_response(code);s.send_header("Content-Type","application/json");s.send_header("Content-Length",str(len(b)));s.end_headers();s.wfile.write(b)
  def do_GET(s):
    u=urllib.parse.urlparse(s.path);q=urllib.parse.parse_qs(u.query)
    if u.path=="/api/doc":
      with LOCK:return s._j({"v":STORE.get(q["p"][0])})
    if u.path=="/api/list":
      p=q["p"][0];n=len(p.split("/"))
      with LOCK:return s._j({"docs":sorted([[k.split("/")[-1],v] for k,v in STORE.items() if k.startswith(p+"/") and len(k.split("/"))==n+1])})
    if u.path=="/api/all":
      with LOCK:return s._j(STORE)
    if u.path=="/api/reset":
      with LOCK:STORE.clear();return s._j({})
    return super().do_GET()
  def do_POST(s):
    u=urllib.parse.urlparse(s.path);q=urllib.parse.parse_qs(u.query);body=json.loads(s.rfile.read(int(s.headers["Content-Length"])) or b"null")
    p=q["p"][0]
    with LOCK:
      if u.path=="/api/set":STORE[p]=body
      elif u.path=="/api/update":
        if p not in STORE:return s._j({"err":"not-found"},404)
        STORE[p]={**STORE[p],**body}
      elif u.path=="/api/del":STORE.pop(p,None)
      elif u.path=="/api/cas":
        cur=STORE.get(p);import time
        if cur and cur.get("h") and cur["h"]!=body["h"] and cur["exp"]>time.time()*1000:return s._j({"ok":False})
        STORE[p]=body;return s._j({"ok":True})
    return s._j({})
http.server.ThreadingHTTPServer(("127.0.0.1",int(sys.argv[2])),H).serve_forever()
