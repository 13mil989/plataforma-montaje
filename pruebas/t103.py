# V04.91: varios archivos a la vez (formato Tekla: cantidad y marca juntas o separadas, marcas que empiezan con número «2AR-19»),
# encabezado de 2 renglones con «Peso Total» (antes cerraba la tabla y no se leía nada), escaneada «2AR-…» por OCR,
# PDF sin piezas → remisión vacía (antes desaparecía), mensajes visibles y avance
import json, gzip
exec(open('pruebas/t102.py').read().split("O='pruebas/datos/ocr/'")[0])
STORE['modelos-ifc/o1/333/parte-000.gz']=gzip.compress(open('pruebas/datos/nave_ocr2.ifc','rb').read())
D='pruebas/datos/remisiones/'
ESP=['2AR-19 x1','2AR-4 x1','2AR-5 x1','2AR-6 x1','AR-6 x1','AR-7 x1','AR-8 x2']
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1440,'height':900}); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    pg.context.route('**/*', handle3); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    pg.evaluate("window.remisionBlocks.length=0; renderRemisionBlocks(); switchMainTab('remisiones')")
    pg.set_input_files('#remisionFileInput', [D+'tekla_junto.pdf', D+'tekla_uno.pdf', D+'tekla_separado.pdf', D+'vacia.pdf', 'pruebas/datos/ocr/josue_2ar.pdf'])
    pg.wait_for_timeout(1500)
    vis=pg.evaluate("!document.getElementById('remProg').hidden && document.querySelector('#remProg b').textContent"); print('avance visible:', vis)
    pg.wait_for_function("remisionBlocks.length>=5", timeout=300000); pg.wait_for_timeout(800)
    B=json.loads(pg.evaluate("JSON.stringify(remisionBlocks.map(b=>[b.name,b.items.map(i=>i.mark+' x'+i.qty)]))"))
    for n,its in B: print(' ', n, its)
    for n in ('tekla_junto','tekla_uno','tekla_separado'):
        got=[x for x in B if x[0]==n][0][1]
        if got!=ESP: errs.append(n+': '+str(got))
    v=[x for x in B if x[0]=='vacia']; print('PDF sin piezas → remisión vacía:', v)
    if not v or v[0][1]: errs.append('el PDF sin piezas debe quedar como remisión vacía')
    esc=[x for x in B if x[0]=='josue_2ar'][0][1]; esp2=['2AR-19 x1','2AR-4 x1','2AR-5 x1','2AR-6 x1','AR-6 x1','AR-7 x1','AR-8 x1']
    print('escaneada 2AR (OCR):', esc)
    if sorted(esc)!=sorted(esp2): errs.append('escaneada 2AR: '+str(esc))
    log=pg.evaluate("document.getElementById('processLogBox').innerText"); visible=pg.evaluate("!document.getElementById('remLogWrap').hidden")
    print('mensajes visibles:', visible, '·', [l for l in log.split('\n') if 'vacia' in l or 'escaneada' in l][:3])
    if not visible or 'vacia' not in log: errs.append('mensajes de la lectura no visibles')
    if not pg.evaluate("document.getElementById('remProg').hidden"): errs.append('el avance debe ocultarse al terminar')
    pg.evaluate("remVista({modo:'detalle'}); document.getElementById('remisionBlocksList').scrollIntoView()"); pg.screenshot(path='/tmp/rem_varios.png')
    print('errors', errs)
