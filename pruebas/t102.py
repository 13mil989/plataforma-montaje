# V04.90: lector OCR de tablas para remisiones escaneadas (renglón por renglón, columnas, corrección con el modelo)
# 1) captura real de una remisión de Josué (baja resolución, recuadro dibujado) · 2) remisión escaneada sintética de 40 renglones
import json, gzip, os, sys
src=open('pruebas/t100.py').read().split('D=\'pruebas/datos/remisiones/\'')[0]
exec(src)
STORE['modelos-ifc/o1/333/parte-000.gz']=gzip.compress(open('pruebas/datos/nave_ocr.ifc','rb').read())
T='/tmp/tess/'
TF={'dist':T+'x_tesseract.js-5.1.1.tgz/package/dist/','core':T+'x_tesseract.js-core-5.1.1.tgz/package/','eng':T+'x_tesseract.js-data-eng-1.0.0.tgz/package/4.0.0_best_int/'}
def handle3(route, req):
    u=req.url.split('?')[0]; n=u.rsplit('/',1)[-1]
    if 'tesseract.js@' in u: return route.fulfill(status=200, body=open(TF['dist']+n,'rb').read(), content_type='application/javascript')
    if 'tesseract.js-core' in u: return route.fulfill(status=200, body=open(TF['core']+n,'rb').read(), content_type='application/wasm' if n.endswith('.wasm') else 'application/javascript')
    if 'traineddata' in u: return route.fulfill(status=200, body=open(TF['eng']+'eng.traineddata.gz','rb').read(), content_type='application/octet-stream')
    return handle2(route, req)
O='pruebas/datos/ocr/'
CASOS=sys.argv[1:] or ['josue','sintetica']
R="JSON.stringify(remisionBlocks.map(b=>[b.name,b.items.map(i=>[i.mark,i.qty,i.notes])]))"
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1440,'height':900}); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    pg.context.route('**/*', handle3); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    pg.evaluate("window.remisionBlocks.length=0; renderRemisionBlocks(); window.__dlg.confirmar=async()=>true; switchMainTab('remisiones')")
    if 'josue' in CASOS:
        pg.set_input_files('#remisionFileInput', [O+'josue_captura.pdf'])
        pg.wait_for_function("remisionBlocks.length>=1", timeout=180000); pg.wait_for_timeout(500)
        r=json.loads(pg.evaluate(R))[-1]; got={m:q for m,q,_ in r[1]}; nota={m:n for m,q,n in r[1]}
        print('captura de Josué (letra de ~8 px, con un recuadro dibujado encima de AR-10) →', got)
        esp={'C1069':1,'C1082':1,'C130':1,'C1078':1,'TP-E17':1,'TP-E7':1,'TP-E9':2,'AR-10':1,'AR-9':1}
        ok=sum(1 for k,v in esp.items() if got.get(k)==v); extra=[k for k in got if k not in esp]
        sin_aviso=[k for k in extra if 'Revisar' not in (nota.get(k) or '')]
        print('   aciertos %d/%d · de más: %s · de más SIN aviso «Revisar»: %s' % (ok, len(esp), extra, sin_aviso))
        if ok<6 or sin_aviso: errs.append('captura Josué: %d/%d, sin aviso %s' % (ok,len(esp),sin_aviso))   # (V05.26) la lectura OCR varía 6–7/9 según el equipo; lo importante: lo de más siempre con «Revisar»
    if 'sintetica' in CASOS:
        pg.set_input_files('#remisionFileInput', [O+'escaneada.pdf'])
        pg.wait_for_function("remisionBlocks.some(b=>b.name==='escaneada')", timeout=300000); pg.wait_for_timeout(500)
        r=[x for x in json.loads(pg.evaluate(R)) if x[0]=='escaneada'][0]; got={m:q for m,q,_ in r[1]}
        esp=json.load(open(O+'escaneada_esperado.json'))
        ok=sum(1 for k,v in esp.items() if got.get(k)==v); mal={k:(got.get(k),v) for k,v in esp.items() if got.get(k)!=v}; extra=[k for k in got if k not in esp]
        print('escaneada sintética: aciertos %d/%d · mal: %s · de más: %s' % (ok,len(esp),mal,extra))
        print('   notas:', [(m,n) for m,q,n in r[1] if 'Revisar' in (n or '') or 'corregido' in (n or '')][:12])
        if ok<len(esp) or extra: errs.append('sintética: %d/%d' % (ok,len(esp)))
        # la misma hoja desde «Área de extracción» marcando toda la tabla
        bi=pg.evaluate("remisionBlocks.findIndex(b=>b.name==='escaneada')")
        pg.evaluate("(i)=>remArea(i)", bi); pg.wait_for_timeout(2500)
        pg.evaluate("__remAreaApi.fijar([0.03,0.1,0.97,0.97])")
        pg.wait_for_function("__remAreaApi.estado() && __remAreaApi.estado().items", timeout=300000)
        A=pg.evaluate("__remAreaApi.estado().items.map(i=>[i.mark,i.qty,i.notes])"); ga={m:q for m,q,_ in A}; na={m:n for m,q,n in A}
        oka=sum(1 for k,v in esp.items() if ga.get(k)==v); print('   área de extracción (toda la tabla): aciertos %d/%d · de más %s' % (oka,len(esp),[k for k in ga if k not in esp]))
        pg.screenshot(path='/tmp/rem_ocr_area.png')
        modelo=[k for k in esp if k!='ZX-77']   # ZX-77 no está en el modelo: se acepta mal leída si va marcada «Revisar»
        if any(ga.get(k)!=esp[k] for k in modelo) or [k for k in ga if k not in esp and 'Revisar' not in (na.get(k) or '')]: errs.append('área OCR: %d/%d' % (oka,len(esp)))
    print('errors', errs)
