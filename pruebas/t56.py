# Juego oculto: activación con Alt+8 9 y código 2023, catálogo de camionetas, carreteras y obstáculos, manejo, choque con obras y llegada
import json
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
GEN=open('pruebas/t52.py').read().split('GEN=r"""')[1].split('"""')[0]
GANAR=[]; OBRAS=[]
def handle4(route, req):
    if 'rest/v1/rpc/juego_obras' in req.url: return route.fulfill(status=200, body=json.dumps(OBRAS), content_type='application/json')
    if 'rest/v1/rpc/juego_ganar' in req.url: GANAR.append(json.loads(req.post_data)); return route.fulfill(status=200, body='true', content_type='application/json')
    if 'rest/v1/juego_puntos' in req.url: return route.fulfill(status=200, body=json.dumps([{"user_id":ME,"puntos":10*len(GANAR),"victorias":len(GANAR)}]), content_type='application/json')
    if 'realtime' in req.url: return route.fulfill(status=200, body='{}', content_type='application/json')
    return handle(route, req)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1280,'height':800}); pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.context.route('**/*', handle4); login(pg); pg.wait_for_timeout(1500)
    pg.evaluate(GEN, 7); pg.wait_for_timeout(1500)
    OBRAS.extend([{"id":"o%d"%i,"nombre":n,"ubicacion":u,"preview_path":None} for i,(n,u) in enumerate([("Palenque Tlaxcala","Tlaxcala"),("Bodega Puebla","Puebla"),("Nave Hidalgo","Hidalgo")],1)])
    OBRAS.extend([{"id":"ffff0000-0000-4000-8000-00000000000%d"%i,"nombre":"Obra de otro equipo %d"%i,"ubicacion":"Hidalgo","preview_path":None} for i in (1,2)])
    pg.evaluate("window.__dlgAuto = false")
    pg.keyboard.down('Alt'); pg.keyboard.press('8'); pg.keyboard.press('9'); pg.keyboard.up('Alt'); pg.wait_for_timeout(400)
    print('caja de código:', pg.evaluate("!!document.querySelector('.dlg-fondo .dlg-in')"))
    pg.fill('.dlg-fondo .dlg-in', '2023'); pg.keyboard.press('Enter'); pg.wait_for_timeout(1500)
    print('catálogo de camionetas:', pg.evaluate("[...document.querySelectorAll('.jg-cars button b')].map(b=>b.textContent)"))
    pg.click('.jg-cars [data-k=amarok-rack]'); pg.wait_for_timeout(3500)
    J="window.__juego"
    print('obras en la ciudad:', pg.evaluate("__juego.H.length"), 'de', len(OBRAS), '· calles:', pg.evaluate("__juego.segs.length"), '· mapa:', pg.evaluate("!!document.getElementById('jgMapa')"))
    r=pg.evaluate("({ronda: !!__juego.ronda, obj: __juego.objNombre, obs: (__juego.obs||[]).map(o=>o.t), est: __juego.yo.est})")
    print('ronda:', r['ronda'], 'meta:', r['obj'], 'obstáculos:', {t: r['obs'].count(t) for t in set(r['obs'])}, 'estado:', r['est'])
    pg.wait_for_timeout(3500); print('estado tras la cuenta:', pg.evaluate(J+".yo.est"))
    pg.evaluate("__juego.obs = []")   # pista libre para medir velocidad
    pg.keyboard.down('ArrowUp'); pg.wait_for_timeout(3000); v=pg.evaluate(J+".yo.v"); pg.keyboard.down('Shift'); pg.wait_for_timeout(1500); v2=pg.evaluate(J+".yo.v"); nit=pg.evaluate(J+".yo.nitro"); pg.keyboard.up('Shift'); pg.keyboard.up('ArrowUp')
    print('km/h tras 3 s:', round(v*3.6), '· con turbo:', round(v2*3.6), '· turbo restante:', round(nit,2))
    print('no atraviesa obras:', pg.evaluate("""() => new Promise(res => { const J = __juego, o = J.H.find(h => h.id !== J.ronda.objetivo); J.yo.x = o.x - (o.hx + 14); J.yo.z = o.z; J.yo.h = Math.PI / 2; J.yo.v = 30; J.yo.est = 'corre';
      setTimeout(() => { const dx = J.yo.x - o.x, dz = J.yo.z - o.z; res(!(Math.abs(dx) < o.hx && Math.abs(dz) < o.hz)); }, 1500); })"""))
    pg.evaluate("(()=>{ const J=__juego; J.obs=[{t:'tope', x: J.lx(0), z: J.lz(0)+60, ux:0, uz:1}]; J.yo.est='corre'; J.yo.hitT=new Set(); J.yo.h=0; J.yo.x=J.lx(0); J.yo.z=J.lz(0)+30; J.yo.v=36; })()")
    pg.wait_for_timeout(1500); print('tope a 130 km/h (barrido):', pg.evaluate(J+".yo.est"), '·', pg.evaluate("document.getElementById('jgMsg').textContent")[:55])
    pg.evaluate("(()=>{ const J=__juego; J.obs=[{t:'charco', x: J.lx(0), z: J.lz(0)+60, r:3.6}]; J.yo.est='corre'; J.yo.enCharco=new Set(); J.yo.h=0; J.yo.x=J.lx(0); J.yo.z=J.lz(0)+30; J.yo.v=36; })()")
    pg.wait_for_timeout(1500); print('charco rápido:', pg.evaluate(J+".yo.est"), pg.evaluate(J+".yo.motivo"))
    pg.evaluate("""() => { const J = __juego, c = J.celdas.get(J.ronda.objetivo), a = (J.C - J.RW) / 2; J.obs = []; J.yo.est = 'corre'; J.yo.x = c.x - a - 5; J.yo.z = c.z; J.yo.h = Math.PI / 2; J.yo.v = 6; }""")
    pg.wait_for_timeout(2500); print('llegada:', pg.evaluate(J+".yo.est"), '· reclamo a la base:', len(GANAR), '·', pg.evaluate("document.getElementById('jgMsg').textContent")[:60])
    pg.evaluate("(()=>{ const J=__juego; J.yo.est='corre'; J.yo.x=J.lx(0); J.yo.z=J.lz(1)-20; J.yo.h=Math.PI/2; J.yo.v=25; })()"); pg.wait_for_timeout(700)
    # recién llegado a una ronda ya armada por otro (no está en la lista de salidas): debe poder manejar
    pg.evaluate("""() => { const J = __juego, r0 = J.ronda; J.jugadores = { [J.uid]: { nombre: 'Josué' }, zz: { nombre: 'Pedro', coche: 'np300' } };
      const r = { id: 'rB', objetivo: r0.objetivo, seed: 5, sal: { zz: [J.lx(0), J.lz(0), 0] }, reserva: r0.reserva, cuenta: 300, R: r0.R }; J._t.recibirRonda(r); }""")
    pg.wait_for_timeout(1200); x0=pg.evaluate(J+".yo.x"); z0=pg.evaluate(J+".yo.z")
    pg.keyboard.down('ArrowUp'); pg.wait_for_timeout(1500); pg.keyboard.up('ArrowUp')
    print('recién llegado:', pg.evaluate(J+".yo.est"), '· avanzó (m):', round(((pg.evaluate(J+".yo.x")-x0)**2+(pg.evaluate(J+".yo.z")-z0)**2)**.5))
    # todos pierden → aparece el botón y reinicia para todos
    pg.evaluate("(()=>{ const J=__juego; J._t.moverRemoto({id:'zz', x:J.lx(0), z:J.lz(0), h:0, v:0, est:'fuera', coche:'np300'}); J.yo.est='fuera'; J.yo.motivo='bache'; })()")
    pg.wait_for_timeout(800); print('botón reiniciar visible:', pg.is_visible('#jgReini'), '·', pg.text_content('#jgReini'))
    pg.click('#jgReini'); pg.wait_for_timeout(1500)
    print('ronda nueva:', pg.evaluate(J+".ronda.id") != 'rB', '· estado:', pg.evaluate(J+".yo.est"), '· botón oculto:', not pg.is_visible('#jgReini'))
    pg.screenshot(path='/tmp/t56.png')
    pg.evaluate("(()=>{ const J=__juego; J.yo.est='corre'; J.yo.x=J.lx(1); J.yo.z=J.lz(0)-40; J.yo.h=0; J.yo.v=30; })()"); pg.wait_for_timeout(1500); pg.screenshot(path='/tmp/t56b.png')
    pg.evaluate("window.__dlgAuto = true"); pg.click('#jgSalir'); pg.wait_for_timeout(800); print('salió del juego:', not pg.evaluate(J+".on"))
    print('errors', errs)
