# Juego oculto: activación con Alt+8 9 y código 2023, catálogo de camionetas, carreteras y obstáculos, manejo, choque con obras y llegada
import json
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
GEN=open('pruebas/t52.py').read().split('GEN=r"""')[1].split('"""')[0]
GANAR=[]
def handle4(route, req):
    if 'rest/v1/rpc/juego_ganar' in req.url: GANAR.append(json.loads(req.post_data)); return route.fulfill(status=200, body='true', content_type='application/json')
    if 'rest/v1/juego_puntos' in req.url: return route.fulfill(status=200, body=json.dumps([{"user_id":ME,"puntos":10*len(GANAR),"victorias":len(GANAR)}]), content_type='application/json')
    if 'realtime' in req.url: return route.fulfill(status=200, body='{}', content_type='application/json')
    return handle(route, req)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1280,'height':800}); pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.context.route('**/*', handle4); login(pg); pg.wait_for_timeout(1500)
    pg.evaluate(GEN, 7); pg.wait_for_timeout(1500)
    pg.evaluate("window.__dlgAuto = false")
    pg.keyboard.down('Alt'); pg.keyboard.press('8'); pg.keyboard.press('9'); pg.keyboard.up('Alt'); pg.wait_for_timeout(400)
    print('caja de código:', pg.evaluate("!!document.querySelector('.dlg-fondo .dlg-in')"))
    pg.fill('.dlg-fondo .dlg-in', '2023'); pg.keyboard.press('Enter'); pg.wait_for_timeout(1500)
    print('catálogo de camionetas:', pg.evaluate("[...document.querySelectorAll('.jg-cars button b')].map(b=>b.textContent)"))
    pg.click('.jg-cars [data-k=amarok-rack]'); pg.wait_for_timeout(3500)
    J="window.__juego"
    print('obras:', pg.evaluate("__juego.H && __juego.H.map(o=>[Math.round(o.x),Math.round(o.z),Math.round(o.hx),Math.round(o.hz)])"))
    r=pg.evaluate(J+" && {on: __juego.on, ronda: !!__juego.ronda, obj: __juego.objNombre, segs: (__juego.segs||[]).length, obs: (__juego.obs||[]).map(o=>o.t), est: __juego.yo.est}")
    print('ronda:', r['ronda'], 'meta:', r['obj'], 'carreteras:', r['segs'], 'obstáculos:', {t: r['obs'].count(t) for t in set(r['obs'])}, 'estado:', r['est'])
    pg.wait_for_timeout(3500); print('estado tras la cuenta:', pg.evaluate(J+".yo.est"))
    x0=pg.evaluate(J+".yo.x"); z0=pg.evaluate(J+".yo.z")
    pg.keyboard.down('ArrowUp'); pg.wait_for_timeout(2500); v=pg.evaluate(J+".yo.v"); pg.keyboard.up('ArrowUp')
    print('velocidad tras 2.5 s acelerando (km/h):', round(v*3.6), '· avanzó (m):', round(((pg.evaluate(J+".yo.x")-x0)**2+(pg.evaluate(J+".yo.z")-z0)**2)**.5))
    # choque: apuntar contra una obra que no sea la meta
    print('choque con obra:', pg.evaluate("""() => { const J = __juego, o = J.H.find(h => h.id !== J.ronda.objetivo) || J.H[0]; J.yo.x = o.x - (o.hx + 12); J.yo.z = o.z; J.yo.h = Math.PI / 2; J.yo.v = 15; J.yo.est = 'corre'; return o.id; }""") is not None)
    pg.wait_for_timeout(1500); print('no la atravesó:', pg.evaluate("""() => { const J = __juego, o = J.H.find(h => h.id !== J.ronda.objetivo) || J.H[0]; const dx = J.yo.x - o.x, dz = J.yo.z - o.z, lx = dx * o.c - dz * o.s, lz = dx * o.s + dz * o.c; return !(Math.abs(lx) < o.hx && Math.abs(lz) < o.hz); }"""))
    # tope rápido: la carga se cae
    t=pg.evaluate("""() => { const J = __juego, o = J.obs.find(x => x.t === 'tope'); if (!o) return 'sin topes'; J.yo.est = 'corre'; J.yo.hitT = new Set(); J.yo.h = Math.atan2(o.ux, o.uz); J.yo.x = o.x - o.ux * 6; J.yo.z = o.z - o.uz * 6; J.yo.v = 14; return 'ok'; }""")
    pg.wait_for_timeout(900); print('tope a 50 km/h:', t, '->', pg.evaluate(J+".yo.est"), '·', pg.evaluate("document.getElementById('jgMsg').textContent")[:60])
    # llegar a la meta
    pg.evaluate("""() => { const J = __juego, o = J.H.find(h => h.id === J.ronda.objetivo); J.yo.est = 'corre'; J.yo.x = o.x - (o.hx + 8); J.yo.z = o.z; J.yo.h = Math.PI / 2; J.yo.v = 4; }""")
    pg.wait_for_timeout(2500); print('ronda fin:', pg.evaluate("({fin: !!__juego.ronda.fin, gan: __juego.ronda.ganador, H: __juego.H.length, msg: __juego.msg})")); print('llegada:', pg.evaluate(J+".yo.est"), '· reclamo a la base:', len(GANAR), '·', pg.evaluate("document.getElementById('jgMsg').textContent")[:60])
    pg.screenshot(path='/tmp/t56.png')
    pg.evaluate("window.__dlgAuto = true"); pg.click('#jgSalir'); pg.wait_for_timeout(800); print('salió del juego:', not pg.evaluate(J+".on"))
    print('errors', errs)
