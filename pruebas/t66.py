# V04.46: fases, etapas e hitos en la planeación de montaje (primer rango) con sus pasos (segundo rango); mover y reasignar
import json
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
def dnd(a, b):
    # arrastrar y soltar con los eventos del navegador (lo mismo que hace el mouse)
    pg.evaluate("""([a,b])=>{const s=document.querySelector(a), t=document.querySelector(b), dt=new DataTransfer();
      s.dispatchEvent(new DragEvent('dragstart',{bubbles:true,cancelable:true,dataTransfer:dt}));
      t.dispatchEvent(new DragEvent('dragover',{bubbles:true,cancelable:true,dataTransfer:dt}));
      t.dispatchEvent(new DragEvent('drop',{bubbles:true,cancelable:true,dataTransfer:dt}));
      s.dispatchEvent(new DragEvent('dragend',{bubbles:true,dataTransfer:dt}));}""", [a,b])
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1440,'height':900}, service_workers='block')
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    ctx.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1000)
    pg.evaluate("switchMainTab('secuencia')"); pg.wait_for_timeout(800)
    pg.evaluate("window.__nombres=['Cimentación y columnas','Techumbre','Entrega parcial']; window.__llam=[]; window.__dlg.pedir = async function (m, d) { window.__llam.push(m); if (/Pasos que van/.test(m)) return window.__rango; if (/^Nombre de la/.test(m || '')) return window.__nombres.shift(); return d; }")
    n=pg.evaluate("montajeState.seq.length"); print('pasos:', n)
    if n<5: errs.append('la obra de prueba debería traer 5 pasos')
    pg.evaluate("mtSelectStep(0)"); pg.wait_for_timeout(300)
    pg.click('#mtSeqList .mt-fbar button:has-text("＋ Fase")'); pg.wait_for_timeout(400)
    print('tras la primera fase:', pg.evaluate("[window.__llam, montajeState.fases.map(function(f){return f.nombre})]"))
    pg.evaluate("window.__rango='2'"); 
    f1=pg.evaluate("montajeState.fases[0].id"); pg.click('#mtSeqList .mt-fase[data-fase="%s"] button:has-text("＋ Pasos")' % f1); pg.wait_for_timeout(400)
    pg.evaluate("mtSelectStep(2)"); pg.wait_for_timeout(200)
    pg.click('#mtSeqList .mt-fbar button:has-text("＋ Fase")'); pg.wait_for_timeout(400)
    pg.click('#mtSeqList .mt-fbar button:has-text("＋ Hito")'); pg.wait_for_timeout(400)
    st=pg.evaluate("montajeState.seq.map(function(s){return s.fase||''})"); F=pg.evaluate("montajeState.fases.map(function(f){return [f.id,f.nombre,f.tipo]})")
    print('fases:', F, '· fase de cada paso:', st)
    f2=F[1][0]; f3=F[2][0]
    if [x[1] for x in F]!=['Cimentación y columnas','Techumbre','Entrega parcial'] or F[2][2]!='hito': errs.append('no se crearon las fases con su nombre y tipo')
    if st[:3]!=[f1,f1,f2]: errs.append('el paso activo no entró a la fase nueva o el rango «2» no se asignó')
    print('grupo:', pg.evaluate("document.getElementById('mtGroupBy').value"), '|', ' '.join(pg.inner_text('#mtGroupsBox').split())[:200])
    # arrastrar el paso 4 a la fase «Techumbre» y el paso 5 encima del paso 1
    dnd('#mtSeqList .mt-step[data-k="3"]', '#mtSeqList .mt-fase[data-fase="%s"]' % f2); pg.wait_for_timeout(400)
    dnd('#mtSeqList .mt-step[data-k="4"]', '#mtSeqList .mt-step[data-k="0"]'); pg.wait_for_timeout(400)
    st=pg.evaluate("montajeState.seq.map(function(s){return [s.fase||'', s.date]})"); print('tras arrastrar:', st)
    if st[0][0]!=f1 or st[4][0]!=f2: errs.append('arrastrar no movió los pasos como se esperaba')
    # reasignar con el selector del paso
    pg.select_option('#mtSeqList .mt-step[data-k="4"] .mt-fase-sel', f3); pg.wait_for_timeout(300)
    # mover la fase «Entrega parcial» arriba de todo arrastrándola
    dnd('#mtSeqList .mt-fase[data-fase="%s"]' % f3, '#mtSeqList .mt-fase[data-fase="%s"]' % f1); pg.wait_for_timeout(400)
    print('orden de fases:', pg.evaluate("montajeState.fases.map(function(f){return f.nombre})"))
    if pg.evaluate("montajeState.fases[0].id")!=f3: errs.append('no se reordenó la fase al arrastrarla')
    pg.click('#mtSeqList .mt-fbar button:has-text("Ordenar pasos por fase")'); pg.wait_for_timeout(400)
    orden=pg.evaluate("montajeState.seq.map(function(s){return s.fase||''})"); print('ordenados:', orden)
    if orden!=sorted(orden, key=lambda x: [f3,f1,f2,''].index(x)): errs.append('los pasos no quedaron juntos por fase')
    print('lista:', ' | '.join(pg.inner_text('#mtSeqList').split('\n'))[:500])
    body=pg.evaluate("JSON.stringify(window.__cloudBody().mt)"); B=json.loads(body)
    print('se guarda:', B.get('fases'), [s.get('fase') for s in B['seq']])
    if len(B.get('fases') or [])!=3 or not all(s.get('fase') for s in B['seq'][:4]): errs.append('las fases no se guardan con la obra')
    pg.evaluate("mtApplySync(%s)" % body); pg.wait_for_timeout(400)
    if pg.evaluate("montajeState.fases.length")!=3 or pg.evaluate("montajeState.seq[0].fase")!=orden[0]: errs.append('las fases no se recuperan al cargar')
    pg.screenshot(path='/tmp/t66.png')
    # Gantt: un renglón por fase con sus pasos, avance de montaje y la fecha de hoy
    pg.click('#mtSeqList .mt-fbar button:has-text("Gantt")'); pg.wait_for_timeout(500)
    G=pg.evaluate("mtGanttDatos()"); gt=' '.join(pg.inner_text('#mtGanttM').split())
    print('gantt:', [(r['tipo'], r['n'], r.get('d0'), r.get('d1'), round(r['av'],2)) for r in G['filas']], '|', gt[:300])
    grupos=[r['n'] for r in G['filas'] if r['tipo']!='paso']; pasos=[r for r in G['filas'] if r['tipo']=='paso']
    if grupos[:3]!=['Entrega parcial','Cimentación y columnas','Techumbre'] or len(pasos)!=5: errs.append('el Gantt no muestra las fases con sus pasos')
    if not all(r['d0'] is not None and r['d1']>r['d0'] for r in pasos): errs.append('los pasos del Gantt no tienen fechas')
    if pg.evaluate("document.querySelectorAll('#mtGanttM .gt-hoyl').length")<5 or pg.evaluate("document.querySelectorAll('#mtGanttM .gt-bar').length")<5: errs.append('el Gantt no dibujó barras o la línea de hoy')
    pg.click('#mtGanttM [data-gx]'); pg.wait_for_timeout(200)
    if not pg.evaluate("document.getElementById('mtGanttM').hidden"): errs.append('no se cerró el Gantt')
    b.close()
print('errors', errs)
