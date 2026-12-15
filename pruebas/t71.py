# V04.46: la ventana separada de la pestaña 5 carga Destajos, Partidas, Seguimiento, Incidencias y Almacén (consulta, al día con la principal)
import json
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
def texto(w, side):   # texto visible y lo escrito en los campos (los nombres van en campos de texto)
    return ' '.join(w.evaluate("(()=>{ const e=document.getElementById('%s'); if (!e) return ''; return e.innerText + ' ' + [...e.querySelectorAll('input,textarea')].map(x=>x.value).join(' '); })()" % side).split())
DJ={"id":"dj1","nombre":"Destajo Ruiz","color":"#2563EB","contratista":"Montajes Ruiz","corte":"2026-12-14","precioKg":"","notas":"","items":[]}
PART={"id":"pp1","nombre":"Columnas eje A","clave":"P-01","tipo":"kg","precio":10,"recursos":[],"items":[{"uid":"a%d"%i,"mark":"C","ids":[i],"weightKg":1500} for i in cols[:3]]}
VIS={"id":"v1","fecha":"2026-12-14","autor":"Josué","resumen":"Visita semanal de prueba"}
OBS={"id":"o1","visita":"v1","tipo":"error","texto":"Falta apretar tornillos eje B","ids":[],"zona":"","prioridad":"alta","responsable":"Ruiz","compromiso":"","estado":"pendiente","rev":[],"autor":"Josué","creado":"2026-12-14T10:00:00Z"}
INC={"id":"i1","folio":"INC-001","fecha":"2026-12-14","causa":"suministro","titulo":"Placa base doblada","estado":"pendiente","responsable":"","ids":[],"zona":"","pres":{"lineas":[]},"autor":"Josué","creado":"2026-12-14T10:00:00Z"}
INS={"id":"a1","nombre":"Disco de corte 4.5","unidad":"pieza","consumo":2,"minimo":5,"entrega":3,"proveedor":"","creado":"2026-12-14T10:00:00Z"}
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1440,'height':900}, service_workers='block')
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append('principal: '+str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    ctx.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(2000)
    pg.evaluate("""(()=>{ __destajos().list.push(%s); __partidas().list.push(%s); const s=__seguimiento(); s.visitas.push(%s); s.obs.push(%s);
      __incidencias().list.push(%s); const a=__almacen(); a.items.push(%s); a.movs.push({id:'m1',item:'a1',tipo:'ajuste',cant:3,fecha:'2026-12-14',quien:'',nota:'Existencia inicial',autor:'Josué'}); })()""" % tuple(json.dumps(x) for x in (DJ,PART,VIS,OBS,INC,INS)))
    popups=[]
    ctx.on('page', lambda np: popups.append(np))
    ctx.unroute('**/*')      # una ventana abierta en blanco se queda esperando si hay rutas; el servidor local sirve todo
    pg.evaluate("switchMainTab('montadas')"); pg.wait_for_timeout(500)
    pg.evaluate("popOutTab('montadas')"); pg.wait_for_timeout(9000)
    print('ventanas nuevas:', len(popups))
    if not popups: errs.append('no se abrió la ventana separada')
    else:
        w=popups[0]; w.on('pageerror', lambda e: errs.append('ventana: '+str(e)[:300])); w.on('dialog', lambda d: d.accept())
        w.wait_for_timeout(3000)
        print('ventana:', w.evaluate("({titulo: document.title, modelo: !!(window.__mtViewerApi && __mtViewerApi.hasModel()), modulos: [typeof __destajos, typeof __partidas, typeof __seguimiento, typeof __incidencias, typeof __almacen], obra: (__cloudObra()||{}).nombre})"))
        CASOS=[('destajos','djSide','Destajo Ruiz','dj-ro'),('partidas','ptSide','Columnas eje A','pt-ro'),('seguimiento','sgSide','Falta apretar tornillos','sg-ro'),('incidencias','icSide','Placa base doblada','ic-ro'),('almacen','alSide','Disco de corte','al-ro')]
        for sub, side, txt, ro in CASOS:
            w.click('#mtSubBar [data-sub=%s]' % sub); w.wait_for_timeout(900)
            t=texto(w, side)
            st=w.evaluate("(()=>{ const p=document.getElementById('tabPaneMontadas'), n=document.getElementById('mwRoNote'); return {ro: p.classList.contains('%s'), on: (document.querySelector('#mtSubBar button.on')||{}).dataset.sub, nota: !!n && getComputedStyle(n).display!=='none'}; })()" % ro)
            print(' ', sub, st, '|', t[:160])
            if txt not in t: errs.append('en la ventana separada, %s no muestra «%s»' % (sub, txt))
            if not st['ro']: errs.append('en la ventana separada, %s debería ser solo de consulta' % sub)
            if st['on']!=sub: errs.append('la barra no marca %s' % sub)
            if sub in ('seguimiento','incidencias','almacen') and not st['nota']: errs.append('falta el aviso de consulta en %s' % sub)
        # la principal agrega una incidencia: la ventana la muestra sola
        pg.evaluate("__incidencias().list.push(%s)" % json.dumps(dict(INC, id='i2', folio='INC-002', titulo='Ángulo faltante en cubierta')))
        w.click('#mtSubBar [data-sub=incidencias]'); w.wait_for_timeout(3500)
        t=texto(w, 'icSide'); print('  tras el cambio en la principal:', 'Ángulo faltante' in t, '| contador:', w.inner_text('#icCount'))
        if 'Ángulo faltante' not in t: errs.append('la ventana separada no se puso al día con la principal')
        # la principal no cambia por consultar en la ventana
        print('  principal, incidencias:', pg.evaluate("__incidencias().list.length"), '· destajo activo:', pg.evaluate("__destajos().activo"))
        if pg.evaluate("__incidencias().list.length")!=2: errs.append('la ventana separada alteró los datos de la principal')
        # el álbum se abre en la ventana principal
        w.click('#mtSubBar [data-sub=album]'); w.wait_for_timeout(1200)
        A=pg.evaluate("(document.querySelector('#mtSubBar button.on')||{}).dataset.sub"); print('  álbum → principal:', A, '· ventana sigue en:', w.evaluate("(document.querySelector('#mtSubBar button.on')||{}).dataset.sub"))
        if A!='album': errs.append('el álbum no se abrió en la ventana principal')
        w.click('#mtSubBar [data-sub=mont]'); w.wait_for_timeout(600)
        if w.evaluate("/\\b(dj|pt|sg|ic|al|alb)-on\\b/.test(document.getElementById('tabPaneMontadas').className)"): errs.append('al volver a Montaje quedó otra sub-pestaña activa: '+w.evaluate("document.getElementById('tabPaneMontadas').className"))
    b.close()
print('errors', errs)
