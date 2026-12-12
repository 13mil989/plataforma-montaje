# Recursos de la empresa: alta manual, machote Excel (descargar y cargar), recursos en una partida y validación de costos
import json, re, os, tempfile
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
import openpyxl
RECS=[]; VALS=[]
PART={"list":[{"id":"pt1","nombre":"Columnas","clave":"EST-01","color":"#2563EB","tipo":"kg","precio":42.5,"notas":"","items":[{"uid":"p1","mark":"C1","ids":[1],"weightKg":1500},{"uid":"p2","mark":"C2","ids":[2],"weightKg":1500}],"recursos":[]}]}
def handle3(route, req):
    u=req.url
    if 'supabase.co' in u and '/rest/v1/' in u:
        path=u.split('/rest/v1/')[-1].split('?')[0]; q=u.split('?')[1] if '?' in u else ''
        ok=lambda d,st=200: route.fulfill(status=st, body=json.dumps(d), content_type='application/json')
        single='pgrst.object' in req.headers.get('accept','')
        if path=='recursos':
            if req.method=='GET': return ok(RECS)
            if req.method=='POST':
                b=json.loads(req.post_data); b=b if isinstance(b,list) else [b]; out=[]
                for r in b:
                    ex=[x for x in RECS if x['clave']==r['clave']]
                    if ex: ex[0].update(r); out.append(ex[0])
                    else:
                        r=dict({'id':'r%d'%(len(RECS)+1),'activo':True,'moneda':'MXN','contratista_id':None,'costo':None,'unidad_costo':None,'propiedad':None},**r); RECS.append(r); out.append(r)
                return ok(out[0] if single else out, 201)
            if req.method=='PATCH':
                rid=re.search(r'id=eq\.([^&]+)',q).group(1); b=json.loads(req.post_data)
                for x in RECS:
                    if x['id']==rid: x.update(b); return ok(x if single else [x])
            if req.method=='DELETE':
                rid=re.search(r'id=eq\.([^&]+)',q).group(1); RECS[:]=[x for x in RECS if x['id']!=rid]; return route.fulfill(status=204, body='')
        if path=='validaciones_partida':
            if req.method=='GET': return ok(VALS)
            b=json.loads(req.post_data); b=b if isinstance(b,list) else [b]
            for r in b:
                VALS[:]=[v for v in VALS if not (v['obra_id']==r['obra_id'] and v['partida_id']==r['partida_id'])]; VALS.append(r)
            return ok([],201)
        if path=='estado_obra' and 'partidas' in q: return ok([{"obra_id":"o1","partidas":PART}])
    return handle(route, req)
# machote llenado en Excel (como lo haría el usuario)
wb=openpyxl.Workbook(); wb.remove(wb.active)
def hoja(n, cab, filas):
    ws=wb.create_sheet(n); ws.append(cab); [ws.append(f) for f in filas]
hoja('Contratistas',['Clave','Nombre o razón social','Teléfono','Costo','Unidad del costo','Notas'],[['EJ-CON-01','Ejemplo','',1,'kg',''],['CON-02','Montajes Norte',None,5.2,'kg','']])
hoja('Personal',['Clave','Nombre','Clave del contratista','Oficio o puesto','Teléfono','Costo','Unidad del costo','Notas'],[['PER-01','Ana Ruiz','CON-02','Soldadora','',900,'dia',''],['PER-02','Luis Gil','CON-99','Montador','',800,'dia','']])
hoja('Gruas',['Clave','Descripción','Propia o rentada','Capacidad (t)','Marca y modelo','Número de serie o placas','Proveedor (si es rentada)','Costo','Unidad del costo','Notas'],[['GRU-01','Grúa 50 t','propia',50,'Grove','S1','',1800,'hora',''],['GRU-02','Grúa 90 t','rentada',90,'Liebherr','S2','Rentas MX','$2,500','hora','']])
hoja('Genies',['Clave','Descripción','Propia o rentada','Altura de trabajo (m)','Marca y modelo','Número de serie','Proveedor (si es rentada)','Costo','Unidad del costo','Notas'],[['GEN-01','Genie 14 m','rentada',14,'Z-45','G1','Rentas MX',2200,'dia','']])
hoja('Unidades',['Clave','Descripción','Propia o rentada','Capacidad de carga (t)','Marca y modelo','Placas','Proveedor (si es rentada)','Costo','Unidad del costo','Notas'],[['UNI-01','Plataforma 30 t','propia',30,'Kenworth','ABC','',9500,'viajes','']])
xl=os.path.join(tempfile.gettempdir(),'machote_prueba.xlsx'); wb.save(xl)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1440,'height':900}, accept_downloads=True); pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.context.route('**/*', handle3); login(pg); pg.wait_for_timeout(1500)
    print('botón Recursos visible:', pg.evaluate("!document.getElementById('pRec').hidden"))
    pg.click('#pRec'); pg.wait_for_timeout(800)
    pg.click('#recM [data-a=nuevo]'); pg.wait_for_timeout(300)
    pg.fill('#recM input[name=clave]','con-01'); pg.fill('#recM input[name=nombre]','Estructuras del Sur'); pg.fill('#recM input[name=costo]','4.8'); pg.click('#recM button[type=submit]'); pg.wait_for_timeout(800)
    print('alta manual:', [(r['clave'],r['nombre'],r['costo'],r['unidad_costo']) for r in RECS])
    with pg.expect_download(timeout=60000) as dl: pg.click('#recM [data-a=machote]')
    print('machote descargado:', dl.value.suggested_filename)
    pg.set_input_files('#recM input[type=file]', xl); pg.wait_for_timeout(1500)
    print('cargados:', sorted((r['tipo'],r['clave'],r.get('costo'),r.get('unidad_costo')) for r in RECS))
    print('persona con su contratista:', [(r['clave'], r.get('contratista_id')) for r in RECS if r['tipo']=='persona'])
    pg.click('#recM [data-t=grua]'); pg.wait_for_timeout(300); print('grúas en tabla:', pg.evaluate("document.querySelectorAll('#recM tbody tr').length"))
    pg.click('#recM [data-t=validar]'); pg.wait_for_timeout(1200)
    print('partidas a validar:', pg.evaluate("[...document.querySelectorAll('#recM tbody tr')].map(t=>t.textContent.slice(0,60))"))
    pg.click('#recM [data-a=validar]'); pg.wait_for_timeout(800)
    print('validación guardada:', [(v['partida_id'], v['estado'], v['monto']) for v in VALS])
    print('estado en tabla:', pg.evaluate("document.querySelector('#recM tbody .rc-st').textContent"))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    abrir(pg)
    pg.evaluate("(P) => { const b = window.__cloudBody(); b.partidas = P; window.__cloudApply(b); }", PART)
    pg.evaluate("switchMainTab('montadas')"); pg.click('#mtSubBar [data-sub=partidas]'); pg.wait_for_timeout(1500)
    print('sección de recursos en la partida:', pg.evaluate("!!document.querySelector('#ptSide .pt-rec')"), '· estado:', pg.evaluate("(document.querySelector('#ptSide .pt-val')||{}).textContent"))
    pg.click('#ptSide [data-a=recAdd]'); pg.wait_for_timeout(500)
    gid=[r['id'] for r in RECS if r['clave']=='GRU-01'][0]
    pg.select_option('#ptSide select[data-rf=id]', gid); pg.wait_for_timeout(400)
    pg.fill('#ptSide input[data-rf=cant]', '10'); pg.press('#ptSide input[data-rf=cant]','Tab'); pg.wait_for_timeout(600)
    print('costo de recursos:', pg.evaluate("document.querySelector('#ptSide .pt-rec').innerText.replace(/\\s+/g,' ').slice(-90)"))
    print('después de cambiar la partida:', pg.evaluate("document.querySelector('#ptSide .pt-val').textContent"))
    print('errors', errs)
