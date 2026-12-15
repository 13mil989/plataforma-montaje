# V04.46: comentarios de la obra ligados a piezas del modelo (publicar, responder, resolver, ver las piezas, borrar)
import json, urllib.parse as up
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
OTRO="9f0c1d2e-0000-4000-8000-000000000002"
COM=[{"id":"c-ana","obra_id":"o1","user_id":OTRO,"autor":"Ana","padre":None,"texto":"Falta la placa base en el eje 3","pestana":"visor","piezas":[],"marcas":[],"camara":None,"resuelto":False,"resuelto_por":None,"creado":"2026-12-14T10:00:00Z","editado":None}]
REQ=[]
_h=handle
def handle(route, req):
    u=req.url
    if 'supabase.co' in u and '/rest/v1/comentarios' in u:
        ok=lambda d,st=200: route.fulfill(status=st, body=json.dumps(d), content_type='application/json')
        q=up.unquote(u.split('?',1)[1]) if '?' in u else ''
        REQ.append((req.method, q, req.post_data))
        if req.method=='GET': return ok([r for r in COM if 'obra_id=eq.'+r['obra_id'] in q])
        if req.method=='POST':
            b=json.loads(req.post_data); b=b[0] if isinstance(b,list) else b
            r=dict({"piezas":[],"marcas":[],"camara":None,"resuelto":False,"resuelto_por":None,"editado":None,"padre":None}, **b); r.update(id='c%d'%len(COM), user_id=ME, creado='2026-12-15T1%d:00:00Z'%len(COM)); COM.append(r); return ok([r],201)
        if req.method=='PATCH':
            b=json.loads(req.post_data)
            for r in COM:
                if 'id=eq.'+r['id'] in q: r.update(b)
            return ok([])
        if req.method=='DELETE':
            COM[:]=[r for r in COM if 'id=eq.'+r['id'] not in q]; return ok([])
    return _h(route, req)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1440,'height':900}, service_workers='block')
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    ctx.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(6500)
    print('contador:', pg.inner_text('#btnComentarios'))
    if '1' not in pg.inner_text('#btnComentarios .cm-n'): errs.append('el botón no cuenta el comentario abierto')
    pg.evaluate("document.getElementById('btnComentarios').click()"); pg.wait_for_timeout(700)
    lista=' '.join(pg.inner_text('#cmLista').split()); print('lista:', lista[:200])
    if 'Falta la placa base' not in lista: errs.append('no aparece el comentario de Ana')
    if pg.evaluate("!!document.querySelector('#cmLista [data-c=\"c-ana\"] [data-a=\"borrar\"]')"): errs.append('no debería poder borrar el comentario de otro usuario')
    # comentario ligado a dos piezas
    pg.evaluate("window.__mtViewerApi.select(%s)" % json.dumps(cols[:2])); pg.wait_for_timeout(400)
    print('ligar:', pg.inner_text('#cmLigarT'), pg.evaluate("document.getElementById('cmLigar').checked"))
    pg.evaluate("document.getElementById('cmLigar').checked = true")
    pg.fill('#cmTexto', 'Revisar el plomeo de estas columnas'); pg.click('#cmPublicar'); pg.wait_for_timeout(800)
    post=json.loads([x for x in REQ if x[0]=='POST'][-1][2]); post=post[0] if isinstance(post,list) else post
    print('publicado:', post)
    if post.get('piezas')!=cols[:2] or not post.get('marcas') or not post.get('camara') or post.get('autor')!='Josué' or post.get('obra_id')!='o1': errs.append('el comentario no se ligó a las piezas, la cámara y la obra')
    mio=COM[-1]['id']
    # responder
    pg.click('#cmLista [data-c="%s"] [data-a="responder"]' % mio); pg.wait_for_timeout(300)
    pg.fill('#cmLista .cm-rt', 'Ya se corrigió'); pg.click('#cmLista [data-a="enviar"]'); pg.wait_for_timeout(800)
    if not any(r.get('padre')==mio and r['texto']=='Ya se corrigió' for r in COM): errs.append('no se guardó la respuesta')
    if 'Ya se corrigió' not in pg.inner_text('#cmLista'): errs.append('no aparece la respuesta')
    # ver las piezas: limpia la selección y la recupera
    pg.evaluate("window.clearSelection && window.clearSelection()"); pg.wait_for_timeout(300)
    pg.click('#cmLista [data-c="%s"] .cm-pz' % mio); pg.wait_for_timeout(500)
    sel=pg.evaluate("window.__mtViewerApi.getSelection().raw"); print('seleccion:', sel)
    if not set(cols[:2])<=set(sel): errs.append('«ver piezas» no seleccionó las piezas del comentario')
    # resolver el de Ana (admin) y el filtro
    pg.click('#cmLista [data-c="c-ana"] [data-a="resolver"]'); pg.wait_for_timeout(800)
    if not COM[0]['resuelto'] or COM[0]['resuelto_por']!='Josué': errs.append('no se resolvió el comentario')
    if 'Falta la placa base' in pg.inner_text('#cmLista'): errs.append('el resuelto sigue en «Abiertos»')
    pg.select_option('#cmFiltro', 'resueltos'); pg.wait_for_timeout(300)
    if 'Resuelto por Josué' not in pg.inner_text('#cmLista'): errs.append('no aparece en «Resueltos»')
    # borrar la respuesta propia
    pg.select_option('#cmFiltro', 'todos'); pg.wait_for_timeout(300)
    rid=[r['id'] for r in COM if r.get('padre')==mio][0]
    pg.click('#cmLista [data-c="%s"] [data-a="borrar"]' % rid); pg.wait_for_timeout(800)
    if any(r['id']==rid for r in COM): errs.append('no se borró la respuesta')
    print('quedan:', [(r['autor'], r['texto'], r['resuelto']) for r in COM], '| contador:', pg.inner_text('#btnComentarios'))
    b.close()
print('errors', errs)
