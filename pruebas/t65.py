# V04.46: informe global rápido (peso, semana, proyección, nómina y recursos, obras entregadas con carta de entrega)
import json, urllib.parse as up, datetime
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
hoy=datetime.date.today(); L=hoy-datetime.timedelta(days=hoy.weekday())
def f(n): return (L+datetime.timedelta(days=n)).isoformat()
P=lambda i,kg,**k: dict({"uid":"q%d"%i,"key":i,"kind":"p","mark":"M%d"%i,"ids":[i],"weightKg":kg},**k)
MT_O1={"mounted":[P(1,3000,date=f(0)),P(2,2000,date=f(1)),P(3,4000,date=f(-5))],
       "supply":{"blocks":[{"name":"R-9","date":f(1),"weightKg":8000,"ids":[1,2,4,5]}]},
       "seq":[{"date":f(-3),"items":[P(7,1000)]},{"date":f(7),"items":[P(4,1500),P(5,2500)]},{"date":f(9),"items":[P(6,3000)]},{"date":f(20),"items":[P(8,9000)]}]}
OBRAS[:]=[{"id":"o1","nombre":"Palenque Tlaxcala","ubicacion":"Tlaxcala"},{"id":"o2","nombre":"Nave Hidalgo","ubicacion":"Hidalgo"},{"id":"o3","nombre":"Bodega Puebla","ubicacion":"Puebla","estatus":"terminada"}]
T={'bolsa_movimientos':[
    {"obra_id":"o1","fecha":hoy.isoformat(),"tipo":"gasto","estado":"pagado","monto":12000,"pagado":10000,"ref":"corte:k1"},
    {"obra_id":"o1","fecha":hoy.isoformat(),"tipo":"gasto","estado":"autorizado","monto":3000,"pagado":None,"ref":None},
    {"obra_id":"o1","fecha":hoy.isoformat(),"tipo":"gasto","estado":"solicitado","monto":99999,"pagado":None,"ref":None},
    {"obra_id":"o1","fecha":f(-10),"tipo":"gasto","estado":"pagado","monto":4000,"pagado":4000,"ref":None}],
   'cortes_contratista':[{"obra_id":"o1","contratista":"Montajes del Centro","semana":f(-7),"destajo":9000,"mano_obra":7000,"forma":"destajo","a_pagar":8000,"pagado":8000,"estado":"pagado"},
                         {"obra_id":"o1","contratista":"Montajes del Centro","semana":f(0),"destajo":6000,"mano_obra":5000,"forma":None,"a_pagar":None,"pagado":None,"estado":"enviado"}],
   'documentos':[]}
_h=handle
def handle(route, req):
    u=req.url
    if 'supabase.co' in u and '/rest/v1/' in u:
        path=u.split('/rest/v1/')[-1].split('?')[0]
        ok=lambda d,st=200: route.fulfill(status=st, body=json.dumps(d), content_type='application/json')
        obj='pgrst.object' in req.headers.get('accept','')
        if path=='estado_obra' and 'mt' in u and 'resumen' in u:
            return ok([{"obra_id":"o1","guardado_en":"2026-12-10T18:20:00Z","mt":MT_O1,"resumen":{"kgModelo":100000}},{"obra_id":"o2","guardado_en":"2026-12-10T18:20:00Z","mt":{"mounted":[],"seq":[]},"resumen":{"kgModelo":50000}}])
        if path in T:
            if req.method=='GET':
                rows=T[path]
                if path=='documentos': rows=[r for r in rows if 'carta_entrega' in u]
                return ok(rows)
            if req.method=='POST':
                d=json.loads(req.post_data); d=d[0] if isinstance(d,list) else d; d=dict({'id':'doc%d'%len(T[path])},**d); T[path].append(d); return ok(d if obj else [d],201)
    return _h(route, req)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1440,'height':900}, service_workers='block')
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    ctx.route('**/*', handle); login(pg); pg.wait_for_timeout(2500)
    print('botón visible para el admin:', pg.is_visible('#pInf'))
    if not pg.is_visible('#pInf'): errs.append('el admin no ve el botón del informe')
    pg.evaluate("window.__dlg.pedir = async function (m, d) { return %s; }" % json.dumps(hoy.isoformat()))
    pg.click('#pInf'); pg.wait_for_timeout(1500)
    R=pg.evaluate("(function(){var r=window.__informeDatos(); return {tot:r.tot, din:r.din && {sem:r.din.sem,total:r.din.total,tasa:r.din.tasa,proyMo:r.din.proyMo,proyOtros:r.din.proyOtros,proyTotal:r.din.proyTotal,dec:r.din.porDecidir.length,decImp:r.din.decidirImp}, ent:r.entregadas.map(function(x){return x.o.nombre}), sin:r.sinCarta.map(function(o){return o.nombre}), obras:r.filas.map(function(x){return x.o.nombre})};})()")
    print(json.dumps(R))
    t=R['tot']
    esper={'total':150000,'montSem':5000,'supSem':8000,'proyMont':7000,'atrasado':1000,'proySum':4000}
    for k,v in esper.items():
        if round(t[k])!=v: errs.append('%s = %s, se esperaba %s' % (k, t[k], v))
    if R['obras']!=['Palenque Tlaxcala','Nave Hidalgo']: errs.append('la obra terminada no debe contar como activa')
    d=R['din']
    if not d or d['sem']['mo']!=10000 or d['sem']['otros']!=3000 or d['total']!=13000: errs.append('importes de la semana mal: %s' % d)
    if not d or abs(d['tasa']-2)>1e-9 or d['proyMo']!=14000 or d['proyOtros']!=1000 or d['proyTotal']!=15000: errs.append('proyección de costos mal: %s' % d)
    if not d or d['dec']!=1 or d['decImp']!=6000: errs.append('cortes por decidir mal')
    if R['sin']!=['Bodega Puebla'] or R['ent']: errs.append('la obra terminada sin carta debe aparecer para subirla')
    print('pantalla:', ' '.join(pg.inner_text('#infM .if-body').split())[:900])
    pg.set_input_files('#infM [data-subir=o3]', files=[{'name':'carta entrega.pdf','mimeType':'application/pdf','buffer':b'%PDF-1.4 carta'}]); pg.wait_for_timeout(1500)
    print('documento:', T['documentos'])
    ent=pg.evaluate("window.__informeDatos().entregadas.map(function(x){return x.o.nombre})"); print('entregadas:', ent)
    if not T['documentos'] or T['documentos'][0]['tipo']!='carta_entrega' or T['documentos'][0]['ref']!=hoy.isoformat(): errs.append('no se guardó la carta de entrega con su fecha')
    if ent!=['Bodega Puebla']: errs.append('la obra con carta de esta semana no aparece como entregada')
    if 'Abrir carta' not in pg.inner_text('#infM'): errs.append('no hay botón para abrir la carta')
    pg.screenshot(path='/tmp/t65.png')
    # un puesto sin el permiso no ve el botón
    v=pg.evaluate("(function(){ var a=document.getElementById('pInf'); return a.hidden; })()")
    print('oculto para admin?:', v)
    b.close()
print('errors', errs)
