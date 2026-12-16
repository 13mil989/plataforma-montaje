# Medir como Trimble Connect: panel, ajuste a vértice con aviso junto al cursor, vista previa con distancia, medida con componentes
# X · Y · Z, lista con borrar una, cambio de unidades, ángulo, Esc
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1440,'height':900}, service_workers='block')
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    ctx.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    pg.evaluate("switchMainTab('montadas')"); pg.wait_for_timeout(1200)
    print('botón:', pg.text_content('#btnMeasureDist'))
    pg.click('#btnMeasureDist'); pg.wait_for_timeout(300)
    print('panel visible:', pg.is_visible('#medPanel'), '· modo', pg.evaluate("document.querySelector('#medPanel .med-modos .on').textContent"))
    # dos piezas en pantalla
    pts = []
    for i in pg.evaluate("__mtViewerApi.allIds()")[::3]:
        c = pg.evaluate("(id) => { const b = __mtViewerApi.boxLocal([id]); if (!b) return null; const r = __mtViewerApi.localToClient([(b[0]+b[3])/2, (b[1]+b[4])/2, (b[2]+b[5])/2]); return r && r.x != null ? [r.x, r.y] : r; }", i)
        if c and 150 < c[0] < 950 and 250 < c[1] < 800 and all(abs(c[0]-q[0]) + abs(c[1]-q[1]) > 120 for q in pts): pts.append(c)
        if len(pts) == 2: break
    a, bb = pts
    pg.mouse.move(a[0], a[1]); pg.wait_for_timeout(300)
    print('marca tipo Trimble:', pg.evaluate("(() => { const m = document.querySelector('.med-marca'); return m && m.style.display !== 'none' ? m.dataset.t : null; })()"))
    pg.mouse.move(a[0]+6, a[1]+30); pg.wait_for_timeout(300)
    pg.screenshot(path='/tmp/t88f.png', clip={'x': a[0]-80, 'y': a[1]-40, 'width': 160, 'height': 140}); pg.mouse.move(a[0], a[1]); pg.wait_for_timeout(300)
    pg.screenshot(path='/tmp/t88b.png', clip={'x': a[0]-90, 'y': a[1]-70, 'width': 180, 'height': 140})
    print('aviso de ajuste:', pg.evaluate("document.querySelector('.med-hint') && document.querySelector('.med-hint').textContent"))
    pg.mouse.click(a[0], a[1]); pg.wait_for_timeout(300)
    print('primer punto (morado pequeño):', pg.evaluate("(() => { const e = document.querySelector('.med-pt.med-pend'); if (!e || e.style.display === 'none') return null; const r = e.getBoundingClientRect(); return [Math.round(r.width), getComputedStyle(e).backgroundColor]; })()"))
    print('puntero rojo:', pg.evaluate("(() => { const c = getComputedStyle(document.getElementById('ifcCanvasContainer')).cursor; return c.includes('DC2626') && !c.includes('ef4444'); })()"))
    pg.mouse.move(bb[0], bb[1], steps=5); pg.wait_for_timeout(300); print('vista previa:', pg.evaluate("document.querySelector('.med-hint').textContent"))
    pg.mouse.click(bb[0], bb[1]); pg.wait_for_timeout(500)
    print('etiquetas:', pg.evaluate("[...document.querySelectorAll('#autoDimLabelsContainer .dim-tag-pill')].filter(e => e.style.display !== 'none').map(e => e.textContent)"))
    print('puntos morados:', pg.evaluate("[...document.querySelectorAll('.med-pt')].filter(e => e.style.display !== 'none').map(e => getComputedStyle(e).backgroundColor)"))
    d0 = pg.evaluate("document.querySelector('#medPanel .med-lista li b').textContent")
    pb = pg.locator('.med-pt[data-e=b]').bounding_box(); sx, sy = pb['x'] + pb['width']/2, pb['y'] + pb['height']/2
    pg.mouse.move(sx, sy); pg.mouse.down(); pg.mouse.move(sx - 150, sy + 40, steps=10); pg.mouse.up(); pg.wait_for_timeout(500)
    print('arrastrar el punto b:', d0, '→', pg.evaluate("document.querySelector('#medPanel .med-lista li b').textContent"), '· sigue 1 medida', pg.evaluate("document.querySelectorAll('#medPanel .med-lista li b').length"))
    pg.screenshot(path='/tmp/t88d.png')
    print('lista:', pg.evaluate("[...document.querySelectorAll('#medPanel .med-lista li')].map(l => l.textContent.replace(/\\s+/g,' ').trim())"))
    pg.select_option('#medPanel select[data-o=unid]', 'm'); pg.wait_for_timeout(300)
    print('en metros:', pg.evaluate("[...document.querySelectorAll('#medPanel .med-lista li b')].map(b => b.textContent)"))
    pg.screenshot(path='/tmp/t88.png')
    pg.click('#medPanel [data-a=del]'); pg.wait_for_timeout(300)
    print('tras borrar:', pg.evaluate("document.querySelectorAll('#medPanel .med-lista li b').length"), 'medidas ·', pg.evaluate("[...document.querySelectorAll('#autoDimLabelsContainer .dim-tag-pill')].filter(e => e.style.display !== 'none').length"), 'etiquetas')
    pg.click('#medPanel [data-a=ang]'); pg.wait_for_timeout(200); print('modo ángulo:', pg.evaluate("document.querySelector('#medPanel .med-modos .on').textContent"))
    pg.select_option('#medPanel select[data-o=unid]', 'mm'); pg.wait_for_timeout(200)
    pg.click('#medPanel [data-a=x]'); pg.wait_for_timeout(200); print('cerrar:', not pg.is_visible('#medPanel'), '· botón activo', pg.evaluate("document.getElementById('btnMeasureDist').classList.contains('active-toggle')"))
    print('errors', errs)
