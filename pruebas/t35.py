import json, time, re
from playwright.sync_api import sync_playwright
UMD=open('vendor/supabase.js').read()
ME="5ebc42d0-e18d-4831-ac6f-72e98219d598"
USER={"id":ME,"email":"13mil989@gmail.com","aud":"authenticated","role":"authenticated","app_metadata":{},"user_metadata":{}}
IDS=json.load(open('pruebas/datos/nave_ids.json'))
cols=IDS['IFCCOLUMN']; beams=IDS['IFCBEAM']
import gzip
STORE={'modelos-ifc/o1/333/parte-000.gz':gzip.compress(open('pruebas/datos/nave.ifc','rb').read()),'modelos-ifc/o1/444/parte-000.gz':gzip.compress(open('pruebas/datos/nave_v2b.ifc','rb').read()),'modelos-ifc/o1/111/parte-000.gz':gzip.compress(open('pruebas/datos/nave_casos.ifc','rb').read()), 'modelos-ifc/o1/111/vista-previa.bin.gz':(open('/tmp/pv.gz','rb').read() if __import__('os').path.exists('/tmp/pv.gz') else b'')}
python_ifc2=open('pruebas/datos/nave12.ifc','rb').read()
STORE['modelos-ifc/o3/222/parte-000.gz']=gzip.compress(python_ifc2)
IFCROWS=[{'id':'v1x','obra_id':'o1','nombre':'nave.ifc','storage_path':'o1/333','version':'gz:1','preview_path':None,'info_path':None,'subido_en':'2026-12-10T10:00:00Z','tamano_bytes':29554,'sha256':None}]
IFCROWS_X=[{'id':'v2','obra_id':'o1','nombre':'nave_v2b.ifc','storage_path':'o1/444','version':'gz:1','preview_path':None,'info_path':None,'subido_en':'2026-12-11T10:00:00Z','tamano_bytes':29736,'sha256':None},{'id':'v1','obra_id':'o1','nombre':'nave.ifc','storage_path':'o1/333','version':'gz:1','preview_path':None,'info_path':None,'subido_en':'2026-12-10T10:00:00Z','tamano_bytes':29554,'sha256':None}]
IFCROWS_OLD=[{'id':'m1','obra_id':'o1','nombre':'nave.ifc','storage_path':'o1/111','version':'gz:1','preview_path':'o1/111/vista-previa.bin.gz','info_path':None,'subido_en':'2026-12-10T20:00:00Z'},
         {'id':'m3','obra_id':'o3','nombre':'bodega.ifc','storage_path':'o3/222','version':'gz:1','preview_path':None,'subido_en':'2026-12-10T20:00:00Z'}]

import datetime
H=datetime.date.today()
def d(n): return (H+datetime.timedelta(days=n)).isoformat()
cols=IDS['IFCCOLUMN']; beams=IDS['IFCBEAM']
U=lambda i:{"uid":"p%d"%i,"key":i,"kind":"p","mark":"X","ids":[i],"weightKg":1500}
SEQ=[{"date":d(-20),"items":[U(i) for i in cols[:6]]},{"date":d(-10),"items":[U(i) for i in cols[6:12]]},{"date":d(-2),"items":[U(i) for i in beams[:8]]},{"date":d(5),"items":[U(i) for i in beams[8:16]]},{"date":d(12),"items":[U(i) for i in cols[12:18]]}]
MOUNT=[dict(U(i),color="#16A34A",date=d(-19)) for i in cols[:6]]+[dict(U(i),color="#16A34A",date=d(-8)) for i in cols[6:10]]
MT2={"mounted":MOUNT,"supply":{"blocks":[{"name":"R-001","ids":beams[:12],"date":d(-3)}]},"seq":SEQ}
BIM0={"v":1,"costo":{"precioKg":42.5,"conceptos":[{"id":"k1","nombre":"Grúa 50 t","unidad":"h","cant":120,"pu":1800,"av":40}],"gastos":[{"id":"g1","fecha":d(-5),"concepto":"Anticipo grúa","monto":90000}],"estimaciones":[]},"sust":{"riesgos":[{"id":"r1","paso":3,"actividad":"Izaje de vigas","riesgo":"Caída de objetos","nivel":"Alto","medidas":"Acordonar zona"}],"residuos":[]},"om":{"reg":{}}}

CAMPOS=[{"clave":k,"etiqueta":e,"tipo":t,"unidad":u,"orden":i+1,"activo":True,"sistema":i<2,"creado_en":"2026-12-11T00:00:00Z"} for i,(k,e,t,u) in enumerate([("nombre","Nombre","texto",None),("ubicacion","Ubicación","texto",None),("proyecto","Proyecto","texto",None),("vendedor","Vendedor","texto",None),("gps","Coordenadas GPS","gps",None),("area","Área","numero","m²"),("kg","Peso","numero","kg"),("presupuesto","Número de presupuesto","texto",None)])]
TODAS=['visor','versiones','secuencia','remisiones','suministro','montadas','destajos','album','resultados','patio','comparativo','visor9','bim']
PA=[{"clave":"admin","nombre":"Administrador","base":"admin","pestanas":TODAS,"sistema":True,"orden":1},{"clave":"supervisor","nombre":"Supervisor","base":"supervisor","pestanas":TODAS[:],"sistema":True,"orden":2},{"clave":"gerente","nombre":"Gerente","base":"gerente","pestanas":TODAS[:],"sistema":True,"orden":3},{"clave":"contratista","nombre":"Contratista","base":"contratista","pestanas":["visor9","album"],"sistema":True,"orden":7},{"clave":"director","nombre":"Director","base":"supervisor","pestanas":TODAS[:],"sistema":False,"orden":2},{"clave":"residente","nombre":"Residente","base":"supervisor","pestanas":TODAS[:],"sistema":False,"orden":5},{"clave":"auxiliar","nombre":"Auxiliar","base":"gerente","pestanas":TODAS[:],"sistema":False,"orden":6}]
PA[1]["orden"]=4; PA[2]["orden"]=3
for x in PA: x["edita"]= x["pestanas"][:] if x["base"] in ("admin","supervisor") else []
USERS=[{"user_id":ME,"email":"13mil989@gmail.com","nombre":"Josué","rol":"admin","activo":True,"perfil_acceso":"admin"},{"user_id":"u2","email":"fego@x.mx","nombre":"Fego","rol":"supervisor","activo":True,"perfil_acceso":"supervisor"},{"user_id":"u3","email":"iris@x.mx","nombre":"Iris","rol":"contratista","activo":True,"perfil_acceso":"contratista"}]
OM=[{"obra_id":"o1","user_id":"u2","rol":"editor"}]
PERFIL_YO={}
CALLS=[]
ESTADO={}
HIST=[]
OBRAS=[{"id":"o1","nombre":"Palenque Tlaxcala","ubicacion":"Tlaxcala","estatus":"montaje","activa":True},{"id":"o2","nombre":"Nave Hidalgo","ubicacion":"Hidalgo","estatus":"terminada","activa":False},{"id":"o3","nombre":"Bodega Puebla","ubicacion":"Puebla"}]
RES=[{"obra_id":"o1","kg_planeados":420000,"kg_suministrados":260000,"kg_montados":150000,"ens_planeados":50,"ens_suministrados":30,"ens_montados":6},
     {"obra_id":"o2","kg_planeados":0,"kg_suministrados":0,"kg_montados":0,"ens_planeados":0,"ens_suministrados":0,"ens_montados":0}]
MT={"mounted":[{"uid":"a27","key":27,"kind":"a","mark":"C1A","ids":[27],"color":"#16A34A"},{"uid":"a39","key":39,"kind":"a","mark":"C1B","ids":[39],"color":"#16A34A"},{"uid":"a63","key":63,"kind":"a","mark":"V1B","ids":[63],"color":"#16A34A"}],"supply":{"blocks":[]},"seq":[]}
FILES={k:open(f,'rb').read() for k,f in [('three','vendor/three/three.module.js'),('orbit','vendor/three/addons/controls/OrbitControls.js'),('wapi','vendor/web-ifc/web-ifc-api.js'),('wasm','vendor/web-ifc/web-ifc.wasm')]}
def handle(route, req):
    u=req.url
    if u.startswith('http://localhost'): return route.continue_()
    if 'supabase-js' in u: return route.fulfill(status=200, body=UMD, content_type='application/javascript')
    if 'three.module.js' in u: return route.fulfill(status=200, body=FILES['three'], content_type='application/javascript')
    if 'OrbitControls.js' in u: return route.fulfill(status=200, body=FILES['orbit'], content_type='application/javascript')
    if 'web-ifc-api.js' in u: return route.fulfill(status=200, body=FILES['wapi'], content_type='application/javascript')
    if 'web-ifc.wasm' in u: return route.fulfill(status=200, body=FILES['wasm'], content_type='application/wasm')
    if 'supabase.co' not in u: return route.abort()
    def ok(d, st=200): return route.fulfill(status=st, body=json.dumps(d), content_type='application/json')
    if '/storage/v1/object/' in u:
        path=u.split('/storage/v1/object/')[1].split('?')[0]
        path=re.sub(r'^(authenticated/)?','',path)
        if path.startswith('sign/') and req.method=='POST':
            p2=path[5:]; CALLS.append(('sign',p2)); return ok({"signedURL":"/object/sign/modelos-ifc/"+p2+"?token=t"})
        if path.startswith('sign/'):
            p2=path[5:]; CALLS.append(('getsigned',p2, p2 in STORE))
            return route.fulfill(status=200, body=STORE[p2], content_type='application/gzip') if p2 in STORE else ok({"error":"nf"},404)
        if path.startswith('list/') and req.method=='POST':
            d=json.loads(req.post_data); pre='modelos-ifc/'+d.get('prefix','').rstrip('/')+'/'
            return ok([{"name":k[len(pre):]} for k in STORE if k.startswith(pre)])
        if path=='copy':
            d=json.loads(req.post_data); a,b='modelos-ifc/'+d['sourceKey'],'modelos-ifc/'+d['destinationKey']
            if a not in STORE: return ok({"error":"nf"},404)
            STORE[b]=STORE[a]; CALLS.append(('copy',a,b)); return ok({"Key":b})
        if req.method=='DELETE':
            for k in json.loads(req.post_data or '{}').get('prefixes',[]): STORE.pop('modelos-ifc/'+k,None); CALLS.append(('rm',k))
            return ok([])
        if req.method in ('POST','PUT'):
            body=req.post_data_buffer; ct=req.headers.get('content-type','')
            if 'multipart' in ct:
                bd=('--'+ct.split('boundary=')[1]).encode(); parts=body.split(bd)
                for prt in parts:
                    if b'filename' in prt or b'name=""' in prt or (b'Content-Type: application/gzip' in prt):
                        h,_,c=prt.partition(b'\r\n\r\n'); body=c[:-2] if c.endswith(b'\r\n') else c
            STORE[path]=body; CALLS.append(('up',path,len(req.post_data_buffer))); return ok({"Key":path})
        CALLS.append(('get',req.method,path, path in STORE))
        if path in STORE: return route.fulfill(status=200, body=STORE[path], content_type='application/gzip')
        return ok({"error":"not found"},404)
    obj='pgrst.object' in req.headers.get('accept','')
    def rows(d):
        if obj: return ok(d[0]) if d else ok({"code":"PGRST116","message":"0 rows"},406)
        return ok(d)
    if '/auth/v1/token' in u: return ok({"access_token":"a.b.c","token_type":"bearer","expires_in":3600,"expires_at":int(time.time())+3600,"refresh_token":"r","user":USER})
    path=u.split('/rest/v1/')[-1].split('?')[0]
    if path=='perfiles':
        if 'user_id=eq.' in u: return rows([dict(USERS[0], **PERFIL_YO)])
        return rows(USERS)
    if path=='perfiles_acceso':
        if req.method=='GET': return rows(sorted(PA,key=lambda x:x['orden']))
        if req.method=='PATCH':
            d=json.loads(req.post_data); k=re.search(r'clave=eq\.([^&]+)',u).group(1); CALLS.append(('pa',k,d))
            for x in PA:
                if x['clave']==k: x.update(d)
            return ok([])
        if req.method=='POST':
            d=json.loads(req.post_data); d=d[0] if isinstance(d,list) else d; d['sistema']=False; d['creado_en']='z'; PA.append(d); CALLS.append(('pa_new',d)); return ok([d],201)
    if path=='obra_miembros' and 'user_id=eq' not in u and req.method=='GET': return rows(OM)
    if path=='rpc/asignar_perfil':
        d=json.loads(req.post_data); CALLS.append(('asig',d))
        for x in USERS:
            if x['user_id']==d['p_user']: x['perfil_acceso']=d['p_perfil']; x['rol']=[p for p in PA if p['clave']==d['p_perfil']][0]['base']
        return ok(None)
    if path=='rpc/admin_asignar_obra':
        d=json.loads(req.post_data); CALLS.append(('obra',d))
        OM[:]=[m for m in OM if not (m['user_id']==d['p_user'] and m['obra_id']==d['p_obra'])]
        if d['p_rol']: OM.append({"obra_id":d['p_obra'],"user_id":d['p_user'],"rol":d['p_rol']})
        return ok(None)
    if path in ('rpc/elegir_modelo','rpc/guardar_proyecto'):
        d=json.loads(req.post_data or '{}'); CALLS.append((path, d))
        if path=='rpc/guardar_proyecto': ESTADO['d']=d['p_datos']; ESTADO['v']=(d['p_version'] or 0)+1; return ok(ESTADO['v'])
        return ok(None)
    if path=='estado_obra_hist': return rows(HIST)
    if path=='rpc/eliminar_obra': CALLS.append(('elim',json.loads(req.post_data))); return ok(None)
    if path=='obras' and req.method=='PATCH':
        d=json.loads(req.post_data); CALLS.append(('patch_obra',u.split('?')[1],d))
        for o in OBRAS:
            if 'id=eq.'+o['id'] in u: o.update(d)
        return ok([{"id":"o1"}])
    if path=='campos_obra':
        if req.method=='GET': return rows(sorted(CAMPOS,key=lambda c:c['orden']))
        if req.method=='PATCH':
            d=json.loads(req.post_data); k=re.search(r'clave=eq\.([^&]+)',u).group(1); CALLS.append(('campo',k,d))
            for c in CAMPOS:
                if c['clave']==k: c.update(d)
            return ok([])
        if req.method=='POST':
            d=json.loads(req.post_data); d=d[0] if isinstance(d,list) else d; d.setdefault('activo',True); d['sistema']=False; d['creado_en']='2026-12-12T00:00:00Z'; CAMPOS.append(d); CALLS.append(('campo_nuevo',d)); return ok([d],201)
    if path=='rpc/admin_limpieza':
        gz=[{"id":r['id'],"obra":"Nave Hidalgo","nombre":r['nombre'],"bytes":len(STORE.get('modelos-ifc/'+r['storage_path']+'/parte-000.gz',b''))} for r in IFCROWS if str(r.get('version','')).startswith('gz:')]
        return ok({"gzip":gz,"huerfanos":[{"bucket":"modelos-ifc","name":"o1/111/vista-previa-viejo.bin.gz","bytes":2500000}],"versiones":[]})
    if path=='rpc/admin_almacenamiento':
        return ok({"generado":"2026-12-11T07:46:45Z","db_total":12834483,"archivos_total":132607646,"sin_obra":0,"obras":[
          {"obra_id":"o1","nombre":"Auditorio Tlaxcala","ubicacion":"Tlaxcala","ifc":37564349,"vistas":5925017,"fotos":48000000,"n_fotos":52,"n_versiones":1,"n_versiones_activas":1,"datos":16854},
          {"obra_id":"o2","nombre":"MEGA PRECIO","ubicacion":"OAXACA","ifc":10643533,"vistas":2404208,"fotos":0,"n_fotos":0,"n_versiones":3,"n_versiones_activas":3,"datos":636}]})
    if path=='obras': return rows(OBRAS)
    if path=='resumen_obra': return rows(RES)
    if path=='obra_miembros': return rows([])
    if path=='estado_obra' and 'datos' in u and 'mt' not in u and ESTADO.get('d'):
        return rows([{"datos":ESTADO['d'],"version":ESTADO['v'],"guardado_en":"2026-12-10T18:20:00Z"}])
    if path=='estado_obra' and 'datos' in u and 'mt' not in u:
        return rows([{"datos":{"app":"plataforma-montaje","version":2,"ifc":"nave.ifc","remisiones":[{"id":"r1","name":"R-001","color":"#2563EB","date":"2026-12-08","items":[{"id":"i1","mark":"C1A","qty":1,"notes":"","checked":True}]}],"mt":MT2,"ifcId":"v1x","bim":BIM0},"version":3,"guardado_en":"2026-12-10T18:20:00Z"}])
    if path=='estado_obra':
        if 'mt' in u: return rows([{"obra_id":"o1","guardado_en":"2026-12-10T18:20:00Z","mt":MT}])
        return rows([])
    if path=='modelos_ifc' and req.method=='DELETE':
        rid=re.search(r'id=eq\.([^&]+)',u).group(1); IFCROWS[:]=[r for r in IFCROWS if r['id']!=rid]; CALLS.append(('delrow',rid)); return route.fulfill(status=204,body='')
    if path=='modelos_ifc':
        if req.method=='POST':
            b=json.loads(req.post_data); b=b[0] if isinstance(b,list) else b; b['id']='m'+str(len(IFCROWS)); b['subido_en']='2026-12-10T20:00:00Z'; IFCROWS.append(b); CALLS.append(('row',b.get('preview_path'))); return rows([b])
        if 'o2' in u and 'obra_id=eq' in u: return rows([])
        if req.method=='GET' and re.search(r'[?&]id=eq\.', u):
            return rows([r for r in IFCROWS if re.search(r'[?&]id=eq\.'+r['id']+r'(&|$)', u)])
        if req.method=='PATCH':
            b=json.loads(req.post_data); CALLS.append(('patch',u.split('?')[1],b))
            for r in IFCROWS:
                if 'id=eq.'+r['id'] in u: r.update(b)
            return rows([])
        return rows(IFCROWS)
    return rows([])
errs=[]
def entrar(pg):
    pg.goto('http://localhost:8766/beta/index.html'); pg.wait_for_timeout(1500); pg.evaluate("document.documentElement.classList.remove('sin-subs')")
    pg.fill('#clEmail','x@x.mx'); pg.fill('#clPass','123456'); pg.click('#clFormLogin button[type=submit]'); pg.wait_for_timeout(3500)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1366,'height':800}); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('dialog', lambda d: d.accept())
    pg.context.route('**/*', handle); entrar(pg)
    pg.evaluate("window.__portal.hide(); document.getElementById('cloudBtn').click()"); pg.wait_for_timeout(600)
    pg.click('#cloudModal [data-tab=accesos]'); pg.wait_for_timeout(1200)
    # Residente: quitar editar en Montaje (deja ver), quitar ver en Remisiones (quita editar)
    pg.click('td[data-pf=residente] .acc-e[data-te=montadas]'); pg.wait_for_timeout(900)
    pg.click('td[data-pf=residente] .acc-t[data-tk=remisiones]'); pg.wait_for_timeout(900)
    # Auxiliar (gerente): editar deshabilitado salvo álbum
    print('aux editar montaje habilitado:', pg.is_enabled('td[data-pf=auxiliar] .acc-e[data-te=montadas]'), '| álbum:', pg.is_enabled('td[data-pf=auxiliar] .acc-e[data-te=album]'))
    pg.click('td[data-pf=auxiliar] .acc-e[data-te=album]'); pg.wait_for_timeout(900)
    r=[x for x in PA if x['clave']=='residente'][0]; a=[x for x in PA if x['clave']=='auxiliar'][0]
    print('residente ve montadas:', 'montadas' in r['pestanas'], 'edita montadas:', 'montadas' in r['edita'], '| ve remisiones:', 'remisiones' in r['pestanas'], 'edita remisiones:', 'remisiones' in r['edita'])
    print('auxiliar edita:', a['edita'])
    pg.screenshot(path='acc7.png')
    pg.close()
    PERFIL_YO.update({"user_id":"u2","email":"fego@x.mx","nombre":"Fego","rol":"supervisor","perfil_acceso":"residente"})
    pg=b.new_page(viewport={'width':1366,'height':800}); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('dialog', lambda d: d.accept())
    pg.context.route('**/*', handle); entrar(pg)
    pg.evaluate("document.querySelector('#pList [data-id=\"o1\"]').click()"); pg.wait_for_timeout(600)
    pg.evaluate("document.getElementById('pGo').click()"); pg.wait_for_timeout(9000)
    pg.evaluate("switchMainTab('montadas')"); pg.wait_for_timeout(500)
    n0=pg.evaluate("window.montajeState.mounted.size")
    pg.evaluate("window.__mtViewerApi.select(%s)" % json.dumps(beams[:2])); pg.evaluate("mtMountSelection()"); pg.wait_for_timeout(500)
    print('montar bloqueado:', pg.inner_text('#cloudToast'), '| montadas', n0, '->', pg.evaluate("window.montajeState.mounted.size"))
    pg.evaluate("mtSeqFromSelection && 0"); 
    pg.click('#mtSubBar [data-sub=destajos]'); pg.wait_for_timeout(500)
    print('destajos solo vista:', pg.evaluate("document.getElementById('tabPaneMontadas').classList.contains('dj-ro')"))
    pg.evaluate("switchMainTab('secuencia')"); pg.wait_for_timeout(500)
    pg.evaluate("window.__mtViewerApi.select(%s); mtSeqFromSelection()" % json.dumps(beams[:2])); pg.wait_for_timeout(400)
    print('secuencia permitida:', pg.evaluate("window.montajeState.seq.length"))
    b.close()
print('errors', errs)
