# Rueda del ratón normalizada: ratones con saltos distintos (100, 300 px, líneas, ráfagas) dan el mismo zoom; velocidad ajustable
import json
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1280,'height':800}); pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.context.route('**/*', handle); login(pg); pg.wait_for_timeout(1500)
    pg.evaluate("""() => { const c = document.createElement('canvas'); c.id = 'cvT'; c.style.cssText = 'position:fixed;left:0;top:0;width:300px;height:300px;z-index:999999'; document.body.appendChild(c);
      window.__rec = []; c.addEventListener('wheel', e => window.__rec.push(e.deltaY)); }""")
    def gira(deltas, mode=0, gap=60):
        pg.evaluate("window.__rec = []")
        for d in deltas:
            pg.evaluate("([d, m]) => document.getElementById('cvT').dispatchEvent(new WheelEvent('wheel', {deltaY: d, deltaMode: m, bubbles: true, cancelable: true, clientX: 50, clientY: 50}))", [d, mode])
            pg.wait_for_timeout(gap)
        return round(sum(pg.evaluate("window.__rec.filter((x, i, a) => true)")) - sum(deltas) * 0 , 1), pg.evaluate("window.__rec")
    # los eventos originales (no marcados) también llegan al lienzo si nadie los detiene: contamos solo los normalizados
    pg.evaluate("""() => { const c = document.getElementById('cvT'); window.__rec = []; c.replaceWith(c.cloneNode()); const n = document.getElementById('cvT'); n.addEventListener('wheel', e => { if (e.__ruedaNorm) window.__rec.push(e.deltaY); }); }""")
    casos = {'ratón 100 px x3': ([100,100,100],0), 'ratón 300 px x3': ([300,300,300],0), 'Firefox 3 líneas x3': ([3,3,3],1), 'ráfaga 25 px x12': ([25]*12,0)}
    for k,(d,m) in casos.items():
        pg.evaluate("window.__rec = []")
        for x in d:
            pg.evaluate("([d, m]) => document.getElementById('cvT').dispatchEvent(new WheelEvent('wheel', {deltaY: d, deltaMode: m, bubbles: true, cancelable: true, clientX: 50, clientY: 50}))", [x, m]); pg.wait_for_timeout(15 if len(d) > 3 else 60)
        print(k, '→ total', round(sum(pg.evaluate("window.__rec")),1))
    # pellizco del touchpad (Ctrl + rueda con saltos chicos): se convierte igual y no hace zoom de la página
    pg.evaluate("window.__rec = []")
    res = []
    for x in [-6]*8:
        res.append(pg.evaluate("(d) => { const ev = new WheelEvent('wheel', {deltaY: d, ctrlKey: true, bubbles: true, cancelable: true, clientX: 50, clientY: 50}); document.getElementById('cvT').dispatchEvent(ev); return ev.defaultPrevented; }", x)); pg.wait_for_timeout(20)
    print('pellizco 8 x -6 → total', round(sum(pg.evaluate("window.__rec")),1), '· página protegida', all(res))
    pg.evaluate("window.__ruedaPaso(-1); window.__ruedaPaso(-1)")
    pg.evaluate("window.__rec = []")
    for x in [100,100,100]:
        pg.evaluate("(d) => document.getElementById('cvT').dispatchEvent(new WheelEvent('wheel', {deltaY: d, bubbles: true, cancelable: true}))", x); pg.wait_for_timeout(60)
    print('más lento (', pg.evaluate("window.__ruedaSens()"), ') → total', round(sum(pg.evaluate("window.__rec")),1), '· etiqueta', pg.text_content('#ruedaLbl'))
    pg.evaluate("window.__ruedaPaso(0)")
    print('errors', errs)
