# V04.72: nivel «Proyecto» (mayor grado): Proyecto → Fase → Etapa → Maniobra en el armado, la lista y el Gantt
import json
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
def dnd(src_sel, dst_sel, frac=0.5):
    pg.evaluate("""([a,b,f])=>{const s=document.querySelector(a), t=document.querySelector(b), dt=new DataTransfer(), r=t.getBoundingClientRect(), y=r.top+r.height*f, x=r.left+r.width/2;
      s.dispatchEvent(new DragEvent('dragstart',{bubbles:true,cancelable:true,dataTransfer:dt}));
      t.dispatchEvent(new DragEvent('dragover',{bubbles:true,cancelable:true,dataTransfer:dt,clientX:x,clientY:y}));
      t.dispatchEvent(new DragEvent('drop',{bubbles:true,cancelable:true,dataTransfer:dt,clientX:x,clientY:y}));
      s.dispatchEvent(new DragEvent('dragend',{bubbles:true,dataTransfer:dt}));}""", [src_sel, dst_sel, frac]); pg.wait_for_timeout(350)
def key(n): return pg.evaluate("(n)=>{const r=mtPrograma().filas.find(x=>x.n===n); return r && r.key}", n)
def sel(n): return '#mtGanttM .gp-tabla .gp-r[data-key="%s"]' % key(n)
def grupos(): return [(r['n'], r['tipo'], r['nivel']) for r in pg.evaluate("mtPrograma()")['filas'] if r['tipo']!='paso']
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1600,'height':900}, service_workers='block')
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    ctx.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1000)
    pg.evaluate("switchMainTab('secuencia')"); pg.wait_for_timeout(800)
    pg.evaluate("window.__n=['Fase vieja','Torreón','Auditorio','Fase 1','Etapa 1']; window.__dlg.pedir = async function (m, d) { return window.__n.shift() || d; }; window.__dlg.confirmar = async function(){ return true; }; 0")
    pg.evaluate("()=>{ var M=montajeState; M.fases.length=0; M.seq.length=0; M.asig.clear(); M.mounted.clear(); mtInvalidate(); }")
    txt=pg.inner_text('#mtArmar'); print('barra:', ' '.join(txt.split()))
    if 'Proyecto' not in txt or txt.index('Proyecto')>txt.index('Fases'): errs.append('falta «① Proyecto» antes de Fases')
    # una fase hecha antes de tener proyectos (como en la obra real)
    pg.click('#mtArmar button:has-text("② Fases")'); pg.wait_for_timeout(200)
    pg.evaluate("()=>{const a=window.__mtViewerApi, ids=a.allIds().sort((x,y)=>x-y); a.select(ids.slice(0,10));}")
    pg.click('#mtArmar button:has-text("Asignar selección")'); pg.wait_for_timeout(300)
    # ① Proyecto: las 10 piezas de la fase vieja + 20 más → «Torreón» (la fase vieja se mete completa al proyecto); el resto → «Auditorio»
    pg.click('#mtArmar button:has-text("① Proyecto")'); pg.wait_for_timeout(300)
    pg.evaluate("()=>{const a=window.__mtViewerApi, ids=a.allIds().sort((x,y)=>x-y); a.select(ids.slice(0,30));}")
    pg.click('#mtArmar button:has-text("Asignar selección")'); pg.wait_for_timeout(300)
    pg.click('#mtArmar button:has-text("🎯 Pendientes")'); pg.wait_for_timeout(200)
    pg.click('#mtArmar button:has-text("Asignar selección")'); pg.wait_for_timeout(300)
    G=grupos(); print('1:', G)
    if G!=[('Torreón','proyecto',0),('Fase vieja','fase',1),('Auditorio','proyecto',0)]: errs.append('la fase vieja no quedó dentro del proyecto Torreón')
    pg.click('#mtArmar button:has-text("🎯 Pendientes")'); pg.wait_for_timeout(200)
    if pg.evaluate("window.__mtViewerApi.getSelection().raw.length")!=0: errs.append('no deberían quedar piezas sin proyecto')
    # ② Fases: aislar Torreón, pendientes = 20 (las que están directo en el proyecto) → «Fase 1»
    pg.evaluate("(id)=>mtFaseAislar(id)", key('Torreón')[2:]); pg.wait_for_timeout(300)
    E=pg.evaluate("mtArmarEstado()"); print('nivel', E['nivel'], 'pend', E['pendientes'])
    if E['nivel']!=1 or E['pendientes']!=20: errs.append('aislar el proyecto no lleva a fases o no cuenta sus pendientes')
    hid=pg.evaluate("()=>{const a=window.__mtViewerApi, ids=a.allIds().sort((x,y)=>x-y); return [a.stateOf(ids[5]).state, a.stateOf(ids[45]).state]}"); print('visible Torreón/Auditorio:', hid)
    if hid[0]==0 or hid[1]!=0: errs.append('aislar el proyecto no ocultó el otro')
    pg.click('#mtArmar button:has-text("🎯 Pendientes")'); pg.wait_for_timeout(200)
    pg.click('#mtArmar button:has-text("Asignar selección")'); pg.wait_for_timeout(300)
    # ③ Etapas en Fase 1 y ④ maniobras
    pg.evaluate("(id)=>mtFaseAislar(id)", key('Fase 1')[2:]); pg.wait_for_timeout(300)
    pg.click('#mtArmar button:has-text("🎯 Pendientes")'); pg.wait_for_timeout(200)
    pg.click('#mtArmar button:has-text("Asignar selección")'); pg.wait_for_timeout(300)
    pg.evaluate("(id)=>mtFaseAislar(id)", key('Etapa 1')[2:]); pg.wait_for_timeout(300)
    pg.click('#mtArmar button:has-text("🎯 Pendientes")'); pg.wait_for_timeout(200)
    pg.click('#mtArmar button:has-text("Asignar selección")'); pg.wait_for_timeout(300)
    P=pg.evaluate("mtPrograma()"); T=[(r['n'],r['tipo'],r['nivel']) for r in P['filas']]; print('2:', T)
    if ('Etapa 1','etapa',2) not in T or ('Maniobra 1','paso',3) not in T: errs.append('no quedó Proyecto → Fase → Etapa → Maniobra')
    # lista: proyecto con «＋ Fase», sangrías
    lista=' '.join(pg.inner_text('#mtSeqList').split()); print('lista:', lista[:260])
    if pg.locator('#mtSeqList .mt-fase.proy').count()!=2: errs.append('la lista no marca los proyectos')
    # Gantt: arrastrar «Fase vieja» dentro de Auditorio; luego meter Torreón (que tiene 3 niveles) dentro de Auditorio se rechaza
    pg.evaluate("mtGantt()"); pg.wait_for_timeout(300)
    dnd(sel('Fase vieja')+' .gp-asa', sel('Auditorio'), 0.6); G=grupos(); print('3:', G)
    if ('Fase vieja','fase',1)!=G[G.index(('Auditorio','proyecto',0))+1]: errs.append('la fase no se movió al otro proyecto')
    G0=grupos(); dnd(sel('Torreón')+' .gp-asa', sel('Auditorio'), 0.6)
    if grupos()!=G0: errs.append('un proyecto con fases y etapas no debe caber dentro de otro')
    # una etapa al encabezado → fase sin proyecto; borrar Torreón → su Fase 1 queda de primer nivel
    dnd(sel('Etapa 1')+' .gp-asa', '#mtGanttM .gp-tabla .gp-h', 0.5); G=grupos(); print('4:', G)
    if ('Etapa 1','fase',0) not in G: errs.append('la etapa no subió a fase')
    pg.evaluate("(k)=>mtPlanBorrar(k, true)", key('Torreón')); pg.wait_for_timeout(300); G=grupos(); print('5:', G)
    if any(x[0]=='Torreón' for x in G) or ('Fase 1','fase',0) not in G: errs.append('al borrar el proyecto sus fases no subieron')
    pg.screenshot(path='/tmp/t94.png')
    d=pg.evaluate("JSON.stringify(mtSerialize())"); pg.evaluate("(d)=>mtApplySync(JSON.parse(d))", d); pg.wait_for_timeout(300)
    if grupos()!=G: errs.append('al recargar cambió la estructura')
    b.close()
print('errors', errs)
