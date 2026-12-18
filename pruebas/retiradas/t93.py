# V04.71: Gantt a pantalla completa; reasignar niveles arrastrando renglones (dentro / antes / nivel superior) y borrar (🗑, Supr)
import json
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
def dnd(src_sel, dst_sel, frac=0.5):
    pg.evaluate("""([a,b,f])=>{const s=document.querySelector(a), t=document.querySelector(b), dt=new DataTransfer(), r=t.getBoundingClientRect(), y=r.top+r.height*f, x=r.left+r.width/2;
      s.dispatchEvent(new DragEvent('dragstart',{bubbles:true,cancelable:true,dataTransfer:dt}));
      t.dispatchEvent(new DragEvent('dragover',{bubbles:true,cancelable:true,dataTransfer:dt,clientX:x,clientY:y}));
      t.dispatchEvent(new DragEvent('drop',{bubbles:true,cancelable:true,dataTransfer:dt,clientX:x,clientY:y}));
      s.dispatchEvent(new DragEvent('dragend',{bubbles:true,dataTransfer:dt}));}""", [src_sel, dst_sel, frac]); pg.wait_for_timeout(350)
def fila(n):
    if n.startswith('Maniobra '): return 'p:'+PID[int(n.split()[1])-1]
    return pg.evaluate("(n)=>{const r=mtPrograma().filas.find(x=>x.n===n); return r && r.key}", n)
def arbol():
    ids={('p:'+v):('Maniobra %d'%(i+1)) for i,v in enumerate(PID)}
    return [(ids.get(r['key'], r['n']), r['tipo'], r['nivel']) for r in pg.evaluate("mtPrograma()")['filas']]
def sel(n): return '#mtGanttM .gp-tabla .gp-r[data-key="%s"]' % fila(n)
def asa(n): return sel(n)+' .gp-asa'
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1600,'height':900}, service_workers='block')
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    ctx.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1000)
    pg.evaluate("switchMainTab('secuencia')"); pg.wait_for_timeout(800)
    pg.evaluate("window.__n=['F1','F2','F3','E1']; window.__dlg.pedir = async function (m, d) { return window.__n.shift() || d; }; window.__dlg.confirmar = async function(){ return true; }; 0")
    pg.evaluate("""async()=>{ var M=montajeState; M.fases.length=0; M.asig.clear(); M.seq.forEach(function(s){s.fase='';});
      await mtFaseNueva('fase'); await mtFaseNueva('fase'); await mtFaseNueva('fase'); var F=M.fases.slice(); await mtPlanEtapa(F[0].id);
      var E=M.fases.find(function(f){return f.tipo==='etapa'}); M.seq[0].fase=E.id; M.seq[1].fase=E.id; M.seq[2].fase=F[1].id; M.seq[3].fase=F[1].id; M.seq[4].fase=F[2].id; mtInvalidate(); }""")
    pg.evaluate("mtGantt()"); pg.wait_for_timeout(400)
    PID=pg.evaluate("montajeState.seq.map(s=>s.id)")
    full=pg.evaluate("()=>{const c=document.querySelector('#mtGanttM .gt-c').getBoundingClientRect(); return [Math.round(c.width), Math.round(c.height)]}"); print('tamaño:', full)
    if full[0]<1590 or full[1]<890: errs.append('el Gantt no ocupa toda la ventana')
    print('inicio:', arbol())
    # maniobra 3 (en F2) → dentro de E1
    dnd(asa('Maniobra 3'), sel('E1'), 0.6); A=arbol(); print('1:', A)
    if A.index(('Maniobra 3','paso',2))!=A.index(('E1','etapa',1))+3: errs.append('la maniobra no entró a E1')
    # F3 (sin etapas) → dentro de F1: se vuelve etapa
    dnd(asa('F3'), sel('F1'), 0.6); A=arbol(); print('2:', A)
    if ('F3','etapa',1) not in A: errs.append('la fase no bajó a etapa dentro de F1')
    # E1 → al encabezado: se vuelve fase de primer nivel
    dnd(asa('E1'), '#mtGanttM .gp-tabla .gp-h', 0.5); A=arbol(); print('3:', A)
    if ('E1','fase',0) not in A: errs.append('la etapa no subió a fase')
    # F2 antes de F1 (borde superior): reordenar
    dnd(asa('F2'), sel('F1'), 0.1); A=arbol(); print('4:', [x for x in A if x[2]==0])
    tops=[x[0] for x in A if x[2]==0]
    if tops.index('F2')>tops.index('F1'): errs.append('no se reordenó F2 antes de F1')
    # F1 (con etapa F3) dentro de F2: se rechaza
    dnd(asa('F1'), sel('F2'), 0.6); A2=arbol()
    if A2!=A: errs.append('una fase con etapas no debería entrar en otra')
    # maniobra 5 a la 🗑
    pg.evaluate("document.getElementById('mtGanttM').classList.add('arrastrando')")
    n0=pg.evaluate("montajeState.seq.length")
    dnd(asa('Maniobra 5'), '#mtGanttM .gp-bote', 0.5); n1=pg.evaluate("montajeState.seq.length"); print('maniobras:', n0, '→', n1)
    if n1!=n0-1: errs.append('soltar en la 🗑 no borró')
    # borrar F2 con Supr: sus maniobras quedan sin fase
    pg.click(sel('F2')+' .gp-n'); pg.keyboard.press('Delete'); pg.wait_for_timeout(400); A=arbol(); print('5:', A)
    if any(x[0]=='F2' for x in A) or ('Sin fase','sin',0) not in A: errs.append('Supr no borró la fase o perdió sus maniobras')
    pg.screenshot(path='/tmp/t93.png')
    # arrastrar la barra de una fase mueve todo
    k=fila('F1'); P0={r['n']:r['ini'] for r in pg.evaluate("mtPrograma()")['filas']}
    box=pg.evaluate("(k)=>{const b=document.querySelector('#mtGanttM .gp-area .gt-bar[data-key=\"'+k+'\"]'); const cu=document.querySelector('#mtGanttM .gp-cuerpo'); cu.scrollLeft=Math.max(0,b.offsetLeft-150); const r=b.getBoundingClientRect(); return [r.left,r.top,r.width,r.height]}", k)
    pg.mouse.move(box[0]+box[2]/2, box[1]+box[3]/2); pg.mouse.down(); pg.mouse.move(box[0]+box[2]/2+40, box[1]+box[3]/2, steps=5); pg.mouse.move(box[0]+box[2]/2+78, box[1]+box[3]/2, steps=5); pg.mouse.up(); pg.wait_for_timeout(400)
    P1={r['n']:r['ini'] for r in pg.evaluate("mtPrograma()")['filas']}; print('F1:', P0['F1'], '→', P1['F1'], '· F3:', P0['F3'], '→', P1['F3'])
    if P1['F1']==P0['F1'] or P1['F3']==P0['F3']: errs.append('arrastrar la fase no movió sus etapas')
    b.close()
print('errors', errs)
