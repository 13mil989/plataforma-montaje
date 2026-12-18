# V04.42: el espacio de trabajo (piezas apagadas, cámara, rejilla) se retoma tal cual: por pestaña y al volver a entrar
import json
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
NUBE={}
_h=handle
def handle(route, req):
    if '/rest/v1/espacios_trabajo' in req.url:
        if req.method=='POST':
            d=json.loads(req.post_data); d=d[0] if isinstance(d,list) else d; NUBE[d['clave']]=d
            return route.fulfill(status=201, body='[]', content_type='application/json')
        m=re.search(r'clave=eq\.([^&]+)', req.url); import urllib.parse as up; k=up.unquote(m.group(1)) if m else None
        r=NUBE.get(k); obj='pgrst.object' in req.headers.get('accept','')
        if obj: return route.fulfill(status=200 if r else 406, body=json.dumps({"datos":r['datos']} if r else {"code":"PGRST116"}), content_type='application/json')
        return route.fulfill(status=200, body=json.dumps([{"datos":r['datos']}] if r else []), content_type='application/json')
    return _h(route, req)
def entrar(pg):
    pg.goto('http://localhost:8766/beta/index.html'); pg.wait_for_timeout(2500)
    if pg.is_visible('#clEmail'):
        pg.fill('#clEmail','x@x.mx'); pg.fill('#clPass','123456'); pg.click('#clFormLogin button[type=submit]'); pg.wait_for_timeout(2500)
    if pg.is_visible('#pGo'): abrir(pg)
    else: pg.wait_for_timeout(9000)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1440,'height':900})
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    ctx.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    print('modelo cargado:', pg.evaluate("__mtViewerApi.hasModel()"))
    S=lambda i: pg.evaluate("__mtViewerApi.stateOf(%d)" % i)
    pg.evaluate("switchMainTab('montadas')"); pg.wait_for_timeout(1200)
    pg.evaluate("__mtViewerApi.select(%s); hideCurrentlySelectedElements()" % json.dumps(cols[:3])); pg.wait_for_timeout(400)
    pg.evaluate("nvxStdView('top'); toggleGroundGrid()"); pg.wait_for_timeout(800)
    w5=pg.evaluate("__wsGet()"); print('pestaña 5 dejada así:', {k:w5[k] for k in ('h','c','g')})
    pg.evaluate("switchMainTab('visor')"); pg.wait_for_timeout(1200)
    s1=S(cols[0]); print('en pestaña 1 la pieza apagada en la 5:', s1)
    if s1['state']==0: errs.append('lo apagado en la pestaña 5 se apagó también en la 1')
    pg.evaluate("switchMainTab('montadas')"); pg.wait_for_timeout(1200)
    s5=S(cols[0]); w=pg.evaluate("__wsGet()"); print('de vuelta en la 5:', s5, {k:w[k] for k in ('h','c','g')})
    if s5['state']!=0: errs.append('al volver a la pestaña 5 no se retomaron las piezas apagadas')
    if w['g']!=w5['g']: errs.append('no se retomó la rejilla')
    pg.evaluate("__wsGuardar()"); pg.wait_for_timeout(300)
    print('guardado:', pg.evaluate("Object.keys(localStorage).filter(k=>k.startsWith('mtws:'))"))
    pg.wait_for_timeout(5000)
    print('en la nube:', list(NUBE.keys()))
    if not NUBE: errs.append('el espacio de trabajo no se subió a la nube')
    pg.evaluate("Object.keys(localStorage).filter(k=>k.startsWith('mtws:')).forEach(k=>localStorage.removeItem(k))")   # como si fuera otra computadora
    entrar(pg); pg.wait_for_timeout(1500)
    print('otra vez dentro, modelo:', pg.evaluate("__mtViewerApi.hasModel()"), '· pestaña:', pg.evaluate("window.__curPaintTab()"))
    pg.evaluate("switchMainTab('montadas')"); pg.wait_for_timeout(1500)
    # (V05.26) en GitHub el equipo es más lento: espera hasta 15 s a que el espacio de trabajo de la nube se retome
    for _ in range(30):
        s5=S(cols[0]); w=pg.evaluate("__wsGet()")
        if s5['state']==0 and w['g']==w5['g']: break
        pg.wait_for_timeout(500)
    print('tras volver a entrar, pestaña 5:', s5, {k:w[k] for k in ('h','c','g')})
    if s5['state']!=0: errs.append('al volver a entrar no se retomaron las piezas apagadas')
    if w['g']!=w5['g']: errs.append('al volver a entrar no se retomó la rejilla')
    if not w['c'] or any(abs(a-b)>0.05 for a,b in zip(w['c'][0]+w['c'][1], w5['c'][0]+w5['c'][1])): errs.append('al volver a entrar no se retomó la cámara')
    print('errors', errs)
