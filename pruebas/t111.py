# V05.04: la app instalada / navegador se quedaba en una versión vieja con conexión lenta: el service worker esperaba 8 s la
# página y, si no llegaba, mostraba la copia guardada y ABANDONABA la descarga (nunca se renovaba). Ahora la descarga sigue y
# se guarda: al volver a abrir llega la versión nueva. Servidor propio que sirve «VIEJA» y luego «NUEVA» con 12 s de retraso.
import http.server, threading, os, re, shutil, tempfile, time, urllib.request
from playwright.sync_api import sync_playwright
errs=[]
D=tempfile.mkdtemp(); os.makedirs(D+'/plataforma-montaje/beta')
shutil.copy('beta/sw.js', D+'/plataforma-montaje/beta/sw.js')
s=open('beta/index.html').read()
for et in ('VIEJA','NUEVA'): open(D+'/%s.html'%et,'w').write(re.sub(r'<meta name="plataforma-build" content="[^"]*"', '<meta name="plataforma-build" content="%s"'%et, s, count=1))
E={'v':'VIEJA','lento':0}
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self,*a,**k): super().__init__(*a, directory=D, **k)
    def log_message(self,*a): pass
    def do_GET(self):
        p=self.path.split('?')[0]
        if p in ('/plataforma-montaje/beta/','/plataforma-montaje/beta/index.html'):
            if E['lento']: time.sleep(E['lento'])
            b=open(D+'/%s.html'%E['v'],'rb').read(); self.send_response(200); self.send_header('Content-Type','text/html; charset=utf-8'); self.send_header('Content-Length',str(len(b))); self.end_headers(); self.wfile.write(b); return
        return super().do_GET()
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8772),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
U='http://127.0.0.1:8772/plataforma-montaje/beta/'
ver=lambda pg: pg.evaluate("document.querySelector('meta[name=plataforma-build]').content")
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(); pg=ctx.new_page()
    for pat in ('**/*supabase.co/**','**/cdn.jsdelivr.net/**','**/cdnjs.cloudflare.com/**','**/fonts.googleapis.com/**','**/fonts.gstatic.com/**'): ctx.route(pat, lambda r: r.abort())
    pg.goto(U, wait_until='domcontentloaded'); pg.wait_for_timeout(3000); pg.reload(wait_until='domcontentloaded'); pg.wait_for_timeout(2000)
    print('1) primera vez:', ver(pg), '· service worker:', pg.evaluate("!!navigator.serviceWorker.controller"))
    E['v']='NUEVA'; E['lento']=12
    pg.reload(wait_until='domcontentloaded'); print('2) con red lenta (copia guardada):', ver(pg))
    pg.wait_for_timeout(9000); pg.reload(wait_until='domcontentloaded'); v=ver(pg); print('3) al volver a abrir:', v)
    if v!='NUEVA': errs.append('la versión nueva no llegó: se queda la copia vieja')
srv.shutdown(); print('errors', errs)
