# V04.86: remisiones PDF — lectura estricta de la tabla (no toma observaciones, totales ni datos de la hoja)
# y reparto exclusivo en el modelo: cada remisión solo recibe las piezas que anota (antes la última se quedaba con las faltantes)
import json, gzip, os
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
STORE['modelos-ifc/o1/333/parte-000.gz']=gzip.compress(open('pruebas/datos/nave_rep.ifc','rb').read())   # 18 columnas «C1» y 28 vigas «V1»
PDFJS='/tmp/pdfjs/package/build/'
def handle2(route, req):
    u=req.url
    if 'pdf.js/3.11.174/pdf.min.js' in u: return route.fulfill(status=200, body=open(PDFJS+'pdf.min.js','rb').read(), content_type='application/javascript')
    if 'pdf.js/3.11.174/pdf.worker.min.js' in u: return route.fulfill(status=200, body=open(PDFJS+'pdf.worker.min.js','rb').read(), content_type='application/javascript')
    return handle(route, req)
D='pruebas/datos/remisiones/'
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1440,'height':900}); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    pg.context.route('**/*', handle2); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    pg.evaluate("window.remisionBlocks.length=0; renderRemisionBlocks()")
    pg.evaluate("switchMainTab('remisiones')")
    pg.set_input_files('#remisionFileInput', [D+'R-01.pdf', D+'R-02.pdf', D+'R-03.pdf']); pg.wait_for_timeout(5000)
    R=json.loads(pg.evaluate("JSON.stringify(remisionBlocks.map(b=>[b.name,b.items.map(i=>i.mark+'x'+i.qty)]))"))
    print('leído:', R)
    esp=[['R-01',['C1x4','V1x3']],['R-02',['C1x4']],['R-03',['C1x2','V1x1']]]
    if R!=esp: errs.append('lectura del PDF: esperado %s' % esp)
    pg.evaluate("remisionBlocks.forEach((b,i)=>b.date='2026-12-0'+(i+1))")
    pg.evaluate("mtUpdateSupply()"); pg.wait_for_timeout(6000)
    S=pg.evaluate("(()=>{const c={};window.ifcIndex.expressIdColorInfoMap.forEach((i,id)=>{if(i&&i.isDirect){c[i.blockName]=(c[i.blockName]||0)+1}});return c})()")
    print('piezas en el modelo por remisión:', S)
    if S!={'R-01':7,'R-02':4,'R-03':3}: errs.append('reparto: cada remisión debe recibir solo lo que anota')
    # más pedidas de las que hay: no se inventan
    pg.evaluate("remisionBlocks[2].items[1].qty=40; mtUpdateSupply()"); pg.wait_for_timeout(6000)
    S=pg.evaluate("(()=>{const c={};window.ifcIndex.expressIdColorInfoMap.forEach((i,id)=>{if(i&&i.isDirect){c[i.blockName]=(c[i.blockName]||0)+1}});return c})()")
    print('con V1x40 en R-03 (el modelo tiene 28, 3 ya en R-01):', S)
    if S.get('R-03')!=2+25: errs.append('R-03 debería quedar con 2 C1 + 25 V1 libres')
    # ---- lista: estado en el modelo, condensar todas, solo embarques, ordenar, agregar partida ----
    pg.evaluate("remisionBlocks[2].items[1].qty=1; remisionBlocks[1].items.push({id:'x',mark:'ZZ9',qty:2,notes:'',checked:true}); renderRemisionBlocks()")
    st=pg.evaluate("[...document.querySelectorAll('#remisionBlocksList .remision-block-card')].map(c=>[c.querySelector('.block-name-input').value,[...c.querySelectorAll('tbody .rem-st')].map(x=>x.textContent.trim())])")
    print('estado por marca (estimado, hay cambios sin aplicar):', st)
    if st[1][1]!=['✔ 4/4','✖ No está']: errs.append('estado por marca')
    pg.evaluate("remCondensarTodas(true)"); n=pg.evaluate("document.querySelectorAll('#remisionBlocksList .block-items-table').length"); print('tablas visibles tras condensar todas:', n)
    if n!=0: errs.append('condensar todas')
    pg.evaluate("toggleBlockCollapse(1)"); n=pg.evaluate("document.querySelectorAll('#remisionBlocksList .block-items-table').length"); print('extender solo una:', n)
    if n!=1: errs.append('extender individual')
    pg.evaluate("remVista({modo:'embarques', orden:'piezas', inv:true})")
    E=pg.evaluate("[...document.querySelectorAll('.rem-emb tbody tr')].map(r=>[...r.cells].slice(1,7).map(c=>c.textContent.trim()))"); print('solo embarques (piezas, mayor a menor):', E)
    if [e[0] for e in E]!=['R-01','R-02','R-03'] or E[0][3]!='7': errs.append('solo embarques / orden')
    pg.evaluate("remVista({orden:'fecha', inv:true})"); E=pg.evaluate("[...document.querySelectorAll('.rem-emb tbody tr')].map(r=>r.cells[1].textContent.trim())"); print('por fecha, invertido:', E)
    if E!=['R-03','R-02','R-01']: errs.append('orden por fecha')
    pg.screenshot(path='/tmp/rem_emb.png')
    pg.evaluate("remVerDetalle(0)"); pg.wait_for_timeout(200)
    pg.evaluate("remAgregarPartida(0)"); pg.wait_for_timeout(200)
    foc=pg.evaluate("document.activeElement && document.activeElement.closest('.remision-block-card') && document.activeElement.closest('.remision-block-card').dataset.b"); print('agregar partida enfoca la nueva marca de R-01:', foc, pg.evaluate("remisionBlocks[0].items.length"))
    if foc!='0' or pg.evaluate("remisionBlocks[0].items.length")!=3: errs.append('agregar partida')
    pg.keyboard.type('V1'); pg.keyboard.press('Tab'); pg.wait_for_timeout(200)
    print('marca capturada a mano:', pg.evaluate("remisionBlocks[0].items[2].mark"))
    if pg.evaluate("remisionBlocks[0].items[2].mark")!='V1': errs.append('editar partida agregada')
    pg.evaluate("remVista({orden:'carga', inv:false})")
    # ---- V04.87: peso y longitud del ensamble según el modelo ----
    pg.evaluate("""()=>{ const ix=window.ifcIndex; let k=0;
      ix.parts.forEach(r=>{ if(r.parentAssemblyId) return; if(r.name==='C1'){ r.weightKg=250; r.lengthMm=6000+(k++%2)*500; } if(r.name==='V1'){ r.weightKg=120.5; r.lengthMm=8000; } });
      window.__ifcVer=(window.__ifcVer||'')+'p'; renderRemisionBlocks(); }""")
    F=pg.evaluate("[...document.querySelectorAll('#remisionBlocksList .remision-block-card')][0]&&[...document.querySelectorAll('#remisionBlocksList .remision-block-card')][0].innerText")
    filas=pg.evaluate("[...document.querySelectorAll('.remision-block-card[data-b=\"0\"] tbody tr')].map(r=>[...r.querySelectorAll('.rem-n')].map(c=>c.textContent.trim()))")
    tot=pg.evaluate("document.querySelector('.remision-block-card[data-b=\"0\"] tfoot').innerText.replace(/\\s+/g,' ')")
    print('R-01 long / peso unit / peso total:', filas, '| pie:', tot)
    if filas[0]!=['6,000–6,500','250.0','1,000.0'] or filas[1]!=['8,000','120.5','361.5']: errs.append('peso y longitud por marca')
    if '1,482.0' not in tot: errs.append('peso total de la remisión')
    pg.screenshot(path='/tmp/rem_det.png')
    print('errors', errs)
