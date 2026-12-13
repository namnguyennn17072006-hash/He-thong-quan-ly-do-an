import json,urllib.request
BASE="http://127.0.0.1:8000"
def call(path,tok=None,method="GET",body=None):
    req=urllib.request.Request(BASE+path,method=method,data=json.dumps(body).encode() if body is not None else None,headers={"Content-Type":"application/json",**({"Authorization":"Bearer "+tok} if tok else {})})
    try:
        with urllib.request.urlopen(req) as r:
            raw=r.read(); return r.status,(json.loads(raw) if raw else None)
    except urllib.error.HTTPError as e:
        raw=e.read(); 
        try: return e.code,json.loads(raw)
        except Exception: return e.code,raw.decode(errors="replace")
def login(e):
    if "@" not in e: e+=("@sis.demo.edu.vn" if any(c.isdigit() for c in e) else "@demo.edu.vn")
    return call("/api/auth/login",method="POST",body={"email":e,"password":"Password@123"})[1]["access_token"]
