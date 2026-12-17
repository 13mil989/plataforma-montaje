# V04.93: pestaña Montaje — botones combinables: Suministro / Montaje / No suministrado (encender-apagar)
# y color del suministro por remisión o de un solo color
import json
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1600,'height':900}); pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.context.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    pg.evaluate("localStorage.removeItem('plat_mont_capas'); switchMainTab('montadas')"); pg.wait_for_timeout(1500)
    pg.evaluate("mtSetView('mont')"); pg.wait_for_timeout(300)
    CNT="""(()=>{ const api=window.__mtViewerApi, ids=api.allIds(), mont=new Set(); montajeState.mounted.forEach(m=>m.ids.forEach(i=>mont.add(+i)));
      const c={montado:0, sumin:0, gris:0, oculto:0}, colores=new Set();
      ids.forEach(i=>{ const o=__mtOverride(+i); if(!o) return; if(o.hide) c.oculto++; else if(o.soft) c.gris++; else if(mont.has(+i)) c.montado++; else { c.sumin++; colores.add(o.rgb.join(',')); } });
      c.coloresSuministro=colores.size; return c; })()"""
    def ver(et):
        r=pg.evaluate(CNT); on=pg.evaluate("[...document.querySelectorAll('.mc-b.on')].map(b=>b.id)"); print(et.ljust(34), r, on); return r
    T=ver('todo encendido')
    pg.evaluate("mtCapa('resto')"); A=ver('sin «No suministrado»')
    pg.evaluate("mtCapa('sum')"); B=ver('solo Montaje (aislar montaje)')
    pg.evaluate("mtCapa('sum'); mtCapa('mont')"); C=ver('solo Suministro (aislar suministro)')
    pg.evaluate("mtCapaColor('uno','#F97316')"); D=ver('Suministro de un solo color')
    pg.evaluate("mtCapa('mont'); mtCapa('resto')"); E=ver('todo, suministro de un color')
    pg.screenshot(path='/tmp/mont_capas.png', clip={'x':0,'y':0,'width':1600,'height':160})
    if not (T['montado'] and T['sumin'] and T['gris'] and not T['oculto']): errs.append('todo encendido')
    if A['gris'] or not A['oculto'] or not A['montado'] or not A['sumin']: errs.append('sin no suministrado')
    if B['sumin'] or B['gris'] or not B['montado']: errs.append('aislar montaje')
    if C['montado'] or C['gris'] or not C['sumin']: errs.append('aislar suministro')
    if D['coloresSuministro']!=1: errs.append('un solo color')
    print('al recargar recuerda:', pg.evaluate("JSON.parse(localStorage.getItem('plat_mont_capas'))"))
    print('errors', errs)
