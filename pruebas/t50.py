# Trabajo sin conexión: borrador en el equipo, aviso «Sin conexión», guardado al volver la señal y recuperación al reabrir la obra
import json
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
OFF=[False]
def handle2(route, req):
    if OFF[0] and 'supabase.co' in req.url: return route.abort('internetdisconnected')
    return handle(route, req)
IDB="""() => new Promise(ok => { const r = indexedDB.open('plataforma-offline', 1); r.onsuccess = () => { const t = r.result.transaction('kv'); const q = t.objectStore('kv').getAllKeys(); q.onsuccess = () => ok(q.result.filter(k => String(k).startsWith('borrador:'))); }; r.onerror = () => ok(['ERR']); })"""
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1280,'height':860})
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('dialog', lambda d: d.accept())
    ctx.route('**/*', handle2); login(pg); abrir(pg)
    n0=pg.evaluate("window.montajeState.mounted.size"); print('montadas al abrir:', n0)
    saves0=len([c for c in CALLS if c[0]=='rpc/guardar_proyecto'])
    # se va la señal
    OFF[0]=True; ctx.set_offline(True); pg.wait_for_timeout(500)
    print('aviso sin conexión visible:', pg.evaluate("!!document.querySelector('#offBadge.on')"))
    pg.evaluate("window.mtClearMounted()"); pg.wait_for_timeout(5000)
    print('montadas tras quitar:', pg.evaluate("window.montajeState.mounted.size"))
    print('borradores en el equipo:', pg.evaluate(IDB))
    pg.keyboard.press('Control+s'); pg.wait_for_timeout(1500)
    print('aviso al guardar sin red:', pg.evaluate("document.getElementById('cloudToast').textContent"))
    # vuelve la señal: guarda solo
    OFF[0]=False; ctx.set_offline(False); pg.wait_for_timeout(4000)
    saves=[c for c in CALLS if c[0]=='rpc/guardar_proyecto'][saves0:]
    print('guardados al volver la señal:', len(saves), 'montadas guardadas:', len(saves[-1][1]['p_datos']['mt']['mounted']) if saves else None)
    pg.wait_for_timeout(4500); print('borradores tras guardar:', pg.evaluate(IDB), 'aviso visible:', pg.evaluate("!!document.querySelector('#offBadge.on')"))
    # otra vez sin señal, se captura y se cierra la pestaña sin guardar
    OFF[0]=True; ctx.set_offline(True)
    pg.evaluate("window.mtClearSeq()"); pg.wait_for_timeout(300)
    print('pasos de secuencia antes de cerrar:', pg.evaluate("window.montajeState.seq.length"))
    pg.wait_for_timeout(5000); print('borradores antes de cerrar:', pg.evaluate(IDB))
    pg.close()
    OFF[0]=False; ctx.set_offline(False)
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('dialog', lambda d: d.accept())
    pg.goto('http://localhost:8766/beta/index.html'); pg.wait_for_timeout(4000); abrir(pg)
    print('pasos de secuencia al reabrir (debe ser 0):', pg.evaluate("window.montajeState.seq.length"))
    toasts=pg.evaluate("document.getElementById('cloudToast').textContent"); print('aviso:', toasts[:90])
    pg.wait_for_timeout(4000)
    s2=[c for c in CALLS if c[0]=='rpc/guardar_proyecto']; print('último guardado con pasos:', len(s2[-1][1]['p_datos']['mt']['seq']))
    print('errors', errs)
