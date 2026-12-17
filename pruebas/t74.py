# V04.49: en Accesos › Usuarios y puestos, el administrador liga la cuenta de un contratista con su nombre en Recursos
src=open('pruebas/t35.py').read().split('errs=[]')[0]
exec(src)
LIGAS=[]
_h35=handle
def handle(route, req):
    u=req.url
    if '/rest/v1/rpc/ligar_contratista' in u:
        d=json.loads(req.post_data); LIGAS.append(d)
        for x in USERS:
            if x['user_id']==d['p_user']: x['contratista']=d['p_contratista']
        return route.fulfill(status=200, body='null', content_type='application/json')
    if '/rest/v1/recursos' in u and req.method=='GET':
        return route.fulfill(status=200, body=json.dumps([{"id":"c1","clave":"CON-01","nombre":"Montajes del Centro","tipo":"contratista","activo":True},{"id":"c2","clave":"CON-02","nombre":"Grúas Apoyo","tipo":"contratista","activo":True},{"id":"p1","clave":"PER-01","nombre":"Luis","tipo":"persona","activo":True}]), content_type='application/json')
    return _h35(route, req)
errs=[]
def entrar(pg):
    pg.goto('http://localhost:8766/beta/index.html'); pg.wait_for_timeout(1500)
    pg.fill('#clEmail','x@x.mx'); pg.fill('#clPass','123456'); pg.click('#clFormLogin button[type=submit]'); pg.wait_for_timeout(3500)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1366,'height':800}); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('dialog', lambda d: d.accept())
    pg.context.route('**/*', handle); entrar(pg)
    pg.evaluate("window.__portal.hide(); document.getElementById('cloudBtn').click()"); pg.wait_for_timeout(600)
    pg.click('#cloudModal [data-tab=accesos]'); pg.wait_for_timeout(1200)
    pg.click('.acc-seg [data-v=usuarios]'); pg.wait_for_timeout(1500)
    n=pg.locator('select[data-ligar]').count(); print('selectores de liga:', n)
    if n!=1: errs.append('debe haber un selector de contratista solo para la cuenta de contratista (Iris)')
    sel='[data-u="u3"] select[data-ligar]'
    ops=pg.evaluate("[...document.querySelectorAll('%s option')].map(o=>o.textContent)" % sel); print('opciones:', ops)
    if 'Grúas Apoyo' not in ops or 'Luis' in ops: errs.append('las opciones deben ser los contratistas de Recursos')
    pg.select_option(sel, 'Grúas Apoyo'); pg.wait_for_timeout(900)
    print('liga:', LIGAS, '·', pg.inner_text('#cloudToast'))
    if LIGAS!=[{'p_user':'u3','p_contratista':'Grúas Apoyo'}]: errs.append('no se guardó la liga del contratista')
    pg.select_option(sel, ''); pg.wait_for_timeout(900)
    if LIGAS[-1]!={'p_user':'u3','p_contratista':None}: errs.append('no se pudo quitar la liga')
    b.close()
print('errors', errs)
