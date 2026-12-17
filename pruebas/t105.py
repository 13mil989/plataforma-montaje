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
    # ---- V04.95: color del montaje por fecha / un color, colores editables y guardados con la obra ----
    MC="""(()=>{ const s=new Set(); montajeState.mounted.forEach(m=>m.ids.forEach(i=>{ const o=__mtOverride(+i); if(o&&!o.hide&&!o.soft) s.add(o.rgb.map(v=>Math.round(v*255)).join(',')); })); return [...s]; })()"""
    pg.evaluate("mtCapaMont('fecha')"); f=pg.evaluate(MC); print('montaje por fecha → colores:', f, '· grupo «Fechas de montaje» quitado:', not pg.evaluate("!!document.getElementById('mcFechas')"))
    if pg.evaluate("!!document.getElementById('mcFechas')"): errs.append('el grupo de fechas debía quitarse')
    if len(f)!=2: errs.append('por fecha: deben ser 2 colores (2 fechas)')
    pg.evaluate("montajeState.capa.fechas[Object.keys(montajeState.capa.fechas).sort()[0]]='#ff00aa'; mtCapaMont('fecha')"); f2=pg.evaluate(MC); print('cambio de color de una fecha →', f2)
    lin=lambda h: pg.evaluate("(h)=>window.__mtViewerApi.hexToRgb(h).map(v=>Math.round(v*255)).join(',')", h)
    if lin('#ff00aa') not in f2: errs.append('cambiar color de una fecha')
    pg.evaluate("mtCapaMont('uno','#123456')"); u=pg.evaluate(MC); print('montaje de un color →', u)
    if u!=[lin('#123456')]: errs.append('montaje un color')
    pg.evaluate("mtCapaMont('fecha')")
    CB=json.loads(pg.evaluate("JSON.stringify(window.__cloudBody().mt.capa)")); print('se guarda con la obra:', {k:CB[k] for k in ('mcolor','mhex','color','hex')}, 'fechas:', CB.get('fechas'))
    if CB.get('mhex')!='#123456' or '#ff00aa' not in (CB.get('fechas') or {}).values(): errs.append('colores no se guardan con la obra')
    pg.evaluate("const body=JSON.parse(JSON.stringify(window.__cloudBody().mt)); localStorage.removeItem('plat_mont_capas'); montajeState.capa={sum:true,mont:true,resto:true,color:'rem',hex:'#000000',mcolor:'uno',mhex:'#000000',fechas:{}}; mtLoadState(body)")
    print('al abrir la obra recupera:', pg.evaluate("JSON.stringify({m:mtCapasEstado().mhex, f:mtCapasEstado().fechas})"))
    if '#ff00aa' not in pg.evaluate("JSON.stringify(mtCapasEstado().fechas)"): errs.append('no recupera colores al abrir')
    pg.evaluate("mtCapa('mont'); mtCapa('mont'); switchMainTab('montadas')"); pg.wait_for_timeout(400)
    r=pg.evaluate("(()=>{const e=document.getElementById('mtMontBar').getBoundingClientRect();return [e.top,e.height]})()"); pg.screenshot(path='/tmp/mont_capas.png', clip={'x':0,'y':r[0]-4,'width':1600,'height':r[1]+8})
    pg.set_viewport_size({'width':1366,'height':900}); pg.wait_for_timeout(400); r=pg.evaluate("(()=>{const e=document.getElementById('mtMontBar').getBoundingClientRect();return [e.top,e.height]})()"); pg.screenshot(path='/tmp/mont_capas_1366.png', clip={'x':0,'y':r[0]-4,'width':1366,'height':r[1]+8})
    if not (T['montado'] and T['sumin'] and T['gris'] and not T['oculto']): errs.append('todo encendido')
    if A['gris'] or not A['oculto'] or not A['montado'] or not A['sumin']: errs.append('sin no suministrado')
    if B['sumin'] or B['gris'] or not B['montado']: errs.append('aislar montaje')
    if C['montado'] or C['gris'] or not C['sumin']: errs.append('aislar suministro')
    if D['coloresSuministro']!=1: errs.append('un solo color')
    print('al recargar recuerda:', pg.evaluate("JSON.parse(localStorage.getItem('plat_mont_capas'))"))
    print('errors', errs)
