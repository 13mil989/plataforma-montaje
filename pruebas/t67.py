# V04.46: vistas guardadas y compartidas entre usuarios (capas, colores, cámara); la del autor no se modifica
import json, urllib.parse as up
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
OTRO="9f0c1d2e-0000-4000-8000-000000000001"
VIS=[{"id":"v-ana","user_id":OTRO,"autor":"Ana","obra_id":"o1","modelo":"nave.ifc","pestana":"visor","nombre":"Ejes sin cubierta","compartida":True,"actualizado":"2026-12-14T10:00:00Z",
      "datos":{"h":[cols[0],1],"l":[],"c":[[30,20,30],[5,0,5],1],"g":False,"p":{str(cols[1]):"#ff0000"}}}]
REQ=[]
_h=handle
def handle(route, req):
    u=req.url
    if 'supabase.co' in u and '/rest/v1/vistas_compartidas' in u:
        ok=lambda d,st=200: route.fulfill(status=st, body=json.dumps(d), content_type='application/json')
        q=up.unquote(u.split('?',1)[1]) if '?' in u else ''
        REQ.append((req.method, q, req.post_data))
        if req.method=='GET': return ok([r for r in VIS if 'obra_id=eq.'+r['obra_id'] in q])
        if req.method=='POST':
            b=json.loads(req.post_data); b=b[0] if isinstance(b,list) else b
            b=dict(b, id='v%d'%len(VIS), user_id=ME, actualizado='2026-12-15T10:00:00Z'); VIS.insert(0,b); return ok([b],201)
        if req.method=='PATCH':
            b=json.loads(req.post_data)
            for r in VIS:
                if 'id=eq.'+r['id'] in q and 'user_id=eq.'+r['user_id'] in q: r.update(b)
            return ok([])
        if req.method=='DELETE':
            VIS[:]=[r for r in VIS if not ('id=eq.'+r['id'] in q and 'user_id=eq.'+r['user_id'] in q)]; return ok([])
    return _h(route, req)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1440,'height':900}, service_workers='block')
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    ctx.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    print('modelo:', pg.evaluate("window.ifcFileName"), '| botón:', pg.evaluate("!!document.getElementById('btnVistas')"))
    VIS[0]['modelo']=pg.evaluate("(window.__versionIfc && window.__versionIfc.activa && window.__versionIfc.activa()) || window.ifcFileName")
    pg.evaluate("document.getElementById('btnVistas').click()"); pg.wait_for_timeout(800)
    print('panel:', ' '.join(pg.inner_text('#vsM').split())[:400])
    if 'Ejes sin cubierta' not in pg.inner_text('#vsOtras') or 'Ana' not in pg.inner_text('#vsOtras'): errs.append('no aparece la vista compartida por Ana')
    # guardar la vista propia y compartirla
    pg.fill('#vsNombre', 'Mi vista de columnas'); pg.click('#vsGuardar'); pg.wait_for_timeout(800)
    post=[json.loads(x[2]) for x in REQ if x[0]=='POST']; post=post[-1] if post else {}
    post=post[0] if isinstance(post,list) else post
    print('se guardó:', {k:(v if k!='datos' else sorted(v.keys())) for k,v in post.items()})
    if post.get('obra_id')!='o1' or post.get('pestana')!='visor' or post.get('compartida') is not True or post.get('autor')!='Josué' or 'c' not in post.get('datos',{}) or 'l' not in post.get('datos',{}):
        errs.append('la vista propia no se guardó con obra, pestaña, autor y datos de la cámara y capas')
    if 'Mi vista de columnas' not in pg.inner_text('#vsMias'): errs.append('la vista propia no aparece en «Mis vistas»')
    # cargar la de Ana: oculta la pieza y pinta de rojo, en mi espacio; su fila no se toca
    n0=len(REQ)
    pg.click('#vsOtras [data-a="cargar"][data-id="v-ana"]'); pg.wait_for_timeout(600)
    w=pg.evaluate("window.__wsGet()"); tp=pg.evaluate("(window.__tabPaint||{}).visor||{}")
    print('tras cargar la de Ana: ocultas', w['h'], '| color', tp.get(str(cols[1])), '| rejilla', w['g'], '| cámara', w['c'])
    if w['h']!=[cols[0],1] or tp.get(str(cols[1]))!='#ff0000' or w['g'] is not False: errs.append('la vista compartida no se aplicó (ocultas, colores o rejilla)')
    if any(x[0] in ('PATCH','DELETE') and 'v-ana' in x[1] for x in REQ[n0:]): errs.append('cargar la vista de Ana intentó modificarla')
    if not pg.evaluate("document.getElementById('vsM').hidden"): errs.append('el panel debía cerrarse al cargar')
    # copiar la de Ana a mis vistas
    pg.evaluate("__vistasAbrir()"); pg.wait_for_timeout(600)
    pg.click('#vsOtras [data-a="copiar"][data-id="v-ana"]'); pg.wait_for_timeout(700)
    mias=pg.inner_text('#vsMias'); print('mis vistas:', ' '.join(mias.split())[:200])
    if 'Ejes sin cubierta (copia)' not in mias: errs.append('no se copió la vista de Ana a mis vistas')
    if VIS[-1]['id']!='v-ana' or VIS[-1]['nombre']!='Ejes sin cubierta' or VIS[-1]['user_id']!=OTRO: errs.append('la vista de Ana cambió')
    # dejar de compartir y borrar la mía (solo filtra por mi usuario)
    mia=[r for r in VIS if r['nombre']=='Mi vista de columnas'][0]['id']
    pg.click('#vsMias [data-a="compartir"][data-id="%s"]' % mia); pg.wait_for_timeout(600)
    pt=[x for x in REQ if x[0]=='PATCH']; print('patch:', pt[-1] if pt else None)
    if not pt or 'user_id=eq.'+ME not in pt[-1][1] or json.loads(pt[-1][2]).get('compartida') is not False: errs.append('dejar de compartir no cambió solo mi vista')
    pg.click('#vsMias [data-a="borrar"][data-id="%s"]' % mia); pg.wait_for_timeout(600)
    if any(r['id']==mia for r in VIS): errs.append('no se borró mi vista')
    print('quedan:', [r['nombre'] for r in VIS])
    b.close()
print('errors', errs)
