# Copia local de TODOS los modelos abiertos: al volver a abrir una obra (aunque se haya abierto otra entre medio) no se descarga el IFC
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
BAJADAS=[]
def handle5(route, req):
    if '/storage/v1/object/' in req.url and 'parte-' in req.url: BAJADAS.append(req.url.split('/')[-2] + '/' + req.url.split('/')[-1])
    return handle(route, req)
def abrir_obra(pg, oid):
    pg.evaluate("window.__cloudHome && window.__cloudHome()"); pg.wait_for_timeout(1500)
    pg.evaluate("document.querySelector('#pList [data-id=\"%s\"]').click()" % oid); pg.wait_for_timeout(600)
    pg.evaluate("document.getElementById('pGo').click()"); pg.wait_for_timeout(9000)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1440,'height':900}, service_workers='block')
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e.stack)[:600])); pg.on('dialog', lambda d: d.accept())
    ctx.route('**/*', handle5); login(pg); pg.wait_for_timeout(1500)
    # modelos de otras obras ya guardados en el equipo (antes solo se conservaba el último abierto)
    pg.evaluate("""async () => { const c = await caches.open('plataforma-ifc-v1'), L = [];
      for (const b of ['oA/901', 'oB/902', 'oC/903']) { await c.put('https://cache.plataforma.local/' + b + '/parte-000.gz', new Response(new Blob([new Uint8Array(1024)]))); L.push(b); }
      localStorage.setItem('plat_cache_ifc', JSON.stringify(L)); }""")
    abrir_obra(pg, 'o1'); n1 = len(BAJADAS); print('abierta:', pg.evaluate('window.__cloudObra && window.__cloudObra() && window.__cloudObra().id'), '· portal', pg.evaluate('window.__portal.isOpen()'))
    abrir_obra(pg, 'o3'); n2 = len(BAJADAS); print('abierta:', pg.evaluate('window.__cloudObra && window.__cloudObra() && window.__cloudObra().id'), pg.evaluate('window.ifcFileName'))
    abrir_obra(pg, 'o1'); n3 = len(BAJADAS)
    print('descargas: o1 =', n1, '· o3 =', n2 - n1, '· o1 otra vez =', n3 - n2, BAJADAS)
    print('se conservan los de otras obras:', pg.evaluate("""async () => { const c = await caches.open('plataforma-ifc-v1'); let n = 0; for (const b of ['oA/901', 'oB/902', 'oC/903']) if (await c.match('https://cache.plataforma.local/' + b + '/parte-000.gz')) n++; return n + ' de 3 · lista ' + localStorage.getItem('plat_cache_ifc'); }"""))
    print('copia local:', pg.evaluate("window.__cacheIfcInfo().then(i => ({modelos: i.modelos, MB: Math.round(i.bytes / 1048576 * 10) / 10}))"))
    pg.click('#wsBtn'); pg.wait_for_timeout(800); print('menú:', pg.text_content('#cacheLbl'))
    print('errors', errs)
