# Selección por ventana como AutoCAD, con ensambles: de izquierda a derecha solo los ensambles completos dentro;
# de derecha a izquierda (cruce) todos los que toca. Lo oculto no cuenta.
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1440,'height':900}, service_workers='block')
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    ctx.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    pg.evaluate("""async () => { const t = await (await fetch('/pruebas/datos/nave_ensambles.ifc')).text(); await window.handleIfcFile(new File([t], 'nave_ensambles.ifc')); }"""); pg.wait_for_timeout(2500)
    pg.evaluate("switchMainTab('montadas')"); pg.wait_for_timeout(1500); pg.evaluate("setSelectionMode('assembly'); window.clearSelection(); window.setCameraPresetView('front')"); pg.wait_for_timeout(1200)
    print('ensambles en el índice:', pg.evaluate("window.ifcIndex.assemblies.size"))
    # caja en pantalla de cada ensamble (por sus partes)
    cajas = pg.evaluate("""(() => { const X = window.ifcIndex, A = __mtViewerApi, out = {};
      X.assemblies.forEach((a, id) => { const kids = [...(X.kidsOf.get(id) || a.childIds || [])]; const b = A.boxLocal(kids); if (!b) return; let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
        for (let i = 0; i < 8; i++) { const r = A.localToClient([i & 1 ? b[3] : b[0], i & 2 ? b[4] : b[1], i & 4 ? b[5] : b[2]]); if (!r) continue; const x = r.x ?? r[0], y = r.y ?? r[1]; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
        out[id] = [x0, y0, x1, y1, a.mark || a.name]; }); return out; })()""")
    print('cajas:', {k: [round(v) for v in c[:4]] for k, c in list(cajas.items())[:3]})
    pg.evaluate("nvxSetNavTool('boxsel')"); pg.wait_for_timeout(200)
    def ventana(x0, y0, x1, y1):
        pg.evaluate("window.clearSelection()"); pg.mouse.move(x0, y0); pg.mouse.down(); pg.mouse.move(x1, y1, steps=6); pg.mouse.up(); pg.wait_for_timeout(500)
        return sorted(pg.evaluate("__mtViewerApi.getSelection().raw"))
    k, c = sorted(cajas.items(), key=lambda kv: kv[1][0])[len(cajas)//2]
    mid = (c[0] + c[2]) / 2
    # mitad izquierda del marco, de izquierda a derecha: no está completo dentro → nada de él
    s1 = ventana(c[0] - 10, c[1] - 10, mid, c[3] + 10)
    # misma mitad pero de derecha a izquierda (cruce): toca el marco → se selecciona
    s2 = ventana(mid, c[1] - 10, c[0] - 10, c[3] + 10)
    # todo el marco de izquierda a derecha → completo dentro
    s3 = ventana(c[0] - 10, c[1] - 10, c[2] + 10, c[3] + 10)
    kid = int(k)
    print('ventana (izq→der) a medio marco incluye el marco:', kid in s1, '· cruce (der→izq):', kid in s2, '· ventana con el marco completo:', kid in s3)
    print('errors', errs)
