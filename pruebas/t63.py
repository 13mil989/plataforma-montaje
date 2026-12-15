# V04.45: corte semanal en Destajos (destajo obtenido vs nómina) → Recursos decide destajo o nómina, pago real, saldo a favor/en contra, anticipos amortizables; incidencias que se cobran al causante
import json, urllib.parse as up, datetime
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
T={'bolsas':[], 'bolsa_movimientos':[], 'cortes_contratista':[], 'anticipos_contratista':[]}; NID=[0]
REC=[{"id":"c1","clave":"CON-01","nombre":"Montajes del Centro","tipo":"contratista","costo":5,"unidad_costo":"kg","activo":True,"moneda":"MXN","contratista_id":None},
     {"id":"p1","clave":"PER-01","nombre":"Juan Pérez","puesto":"Montador","tipo":"persona","costo":900,"unidad_costo":"dia","activo":True,"moneda":"MXN","contratista_id":"c1"}]
def filtra(rows, q):
    for k,v in up.parse_qsl(q):
        if k in ('select','order','limit','offset','columns'): continue
        if k=='or':
            alts=v.strip('()').split(',')
            def okor(r):
                for a in alts:
                    c,op,val=a.split('.',2)
                    if op=='eq' and str(r.get(c))==val: return True
                    if op=='is' and val=='null' and r.get(c) is None: return True
                return False
            rows=[r for r in rows if okor(r)]; continue
        op,_,val=v.partition('.')
        if op=='eq': rows=[r for r in rows if str(r.get(k))==val]
        elif op=='is' and val=='null': rows=[r for r in rows if r.get(k) is None]
    m=re.search(r'limit=(\d+)', q)
    return rows[:int(m.group(1))] if m else rows
_h=handle
def handle(route, req):
    u=req.url
    if 'supabase.co' in u and '/rest/v1/' in u:
        path=u.split('/rest/v1/')[-1].split('?')[0]; q=u.split('?')[1] if '?' in u else ''
        obj='pgrst.object' in req.headers.get('accept','')
        ok=lambda d,st=200: route.fulfill(status=st, body=json.dumps(d), content_type='application/json')
        if path=='recursos': return ok(REC)
        if path in T:
            L=T[path]
            if req.method=='GET': return ok(filtra(L,q)[0] if obj and filtra(L,q) else filtra(L,q))
            if req.method=='POST':
                d=json.loads(req.post_data); d=d[0] if isinstance(d,list) else d; NID[0]+=1
                base={'id':'%s%d'%(path[:2],NID[0]),'creado_en':'2026-12-15T10:00:%02dZ'%NID[0],'pagado':None,'comentario':None,'obra_id':None}
                if path=='bolsas': base.update({'activa':True})
                if path=='bolsa_movimientos': base.update({'ref':None,'firma':None})
                if path=='cortes_contratista': base.update({'forma':None,'amortiza':0,'a_pagar':None,'mov_id':None})
                d=dict(base,**d); L.append(d)
                return ok(d if obj else [d],201)
            if req.method=='PATCH':
                d=json.loads(req.post_data); hit=filtra(L,q)
                for r in hit: r.update(d)
                return ok(hit[0] if obj else hit)
            if req.method=='DELETE':
                hit=filtra(L,q); T[path]=[r for r in L if r not in hit]; return route.fulfill(status=204, body='')
    return _h(route, req)
hoy=datetime.date.today(); lun=hoy-datetime.timedelta(days=hoy.weekday()); lunA=lun-datetime.timedelta(days=7)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1440,'height':900}, service_workers='block')
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    ctx.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    pg.evaluate("window.__dlg.pedir = async function (m, d) { return window.__respuesta != null ? String(window.__respuesta) : d; }")
    pg.evaluate("switchMainTab('montadas')"); pg.wait_for_timeout(1000)
    # ---------- incidencia que se le cobra al causante ----------
    pg.click('#mtSubBar [data-sub=incidencias]'); pg.wait_for_timeout(800)
    pg.click('#icNueva'); pg.wait_for_timeout(500)
    x=pg.evaluate("__incidencias().list[0]"); card='#icSide .sg-ob[data-i="%s"]' % x['id']
    pg.click(card+' [data-a=lnueva]'); pg.wait_for_timeout(300)
    tr=pg.locator(card+' tr[data-l]').nth(0); tr.locator('input[data-lf=pu]').fill('3000'); tr.locator('input[data-lf=pu]').dispatch_event('change'); pg.wait_for_timeout(300)
    pg.select_option(card+' select[data-f=paga]','causante'); pg.wait_for_timeout(300)
    pg.fill(card+' input[data-f=causante]','Transportes López'); pg.locator(card+' input[data-f=causante]').dispatch_event('change'); pg.wait_for_timeout(300)
    pg.click(card+' [data-a=cobrar]'); pg.wait_for_timeout(1500)
    cb=[m for m in T['bolsa_movimientos'] if (m.get('ref') or '').startswith('cobro:')]
    print('cobro autorizado:', [(m['tipo'], m['estado'], m['monto'], m['contratista']) for m in cb], '· bolsas:', [(b0['nombre'], b0['tipo']) for b0 in T['bolsas']])
    if not cb or cb[0]['estado']!='solicitado' or cb[0]['monto']!=3000 or cb[0]['contratista']!='Transportes López': errs.append('no quedó el cobro al causante por cobrar')
    print('tarjeta:', ' '.join(pg.inner_text(card).split())[-160:])
    if 'Por cobrar a Transportes López' not in pg.inner_text(card): errs.append('la incidencia no muestra lo que está por cobrar')
    if x.get('paga') is None and pg.evaluate("__incidencias().list[0].paga")!='causante': errs.append('no se guardó quién paga')
    # ---------- corte semanal en Destajos ----------
    pg.evaluate("""(function(){ var m=window.montajeState.mounted, h=%s, a=%s;
      m.set('z1',{uid:'z1',ids:[%d],mark:'C1',weightKg:1000,date:h}); m.set('z2',{uid:'z2',ids:[%d],mark:'C2',weightKg:2000,date:h}); m.set('z3',{uid:'z3',ids:[%d],mark:'C3',weightKg:500,date:a});
      __destajos().list.push({id:'djA',nombre:'Destajo A',color:'#2563EB',contratista:'Montajes del Centro',corte:h,precioKg:5,notas:'',estado:'borrador',items:[{uid:'z1',ids:[%d],mark:'C1',weightKg:1000},{uid:'z2',ids:[%d],mark:'C2',weightKg:2000},{uid:'z3',ids:[%d],mark:'C3',weightKg:500}]}); })()""" % (json.dumps(hoy.isoformat()), json.dumps((lunA+datetime.timedelta(days=2)).isoformat()), cols[0], cols[1], cols[2], cols[0], cols[1], cols[2]))
    pg.click('#mtSubBar [data-sub=destajos]'); pg.wait_for_timeout(800)
    pg.click('#djCorte'); pg.wait_for_timeout(1500)
    c='#ctM [data-ct="Montajes del Centro"]'
    print('corte de esta semana:', ' '.join(pg.inner_text(c+' .ct-n').split()))
    if '$15,000.00' not in pg.inner_text(c+' .ct-n'): errs.append('el destajo obtenido de la semana no es 15,000 (3,000 kg a $5)')
    print('personal precargado:', pg.input_value(c+' [data-m=nombre]'), pg.input_value(c+' [data-m=costo]'))
    pg.fill(c+' [data-m=cant]','5'); pg.wait_for_timeout(200)
    print('con 5 días:', ' '.join(pg.inner_text(c+' .ct-n').split()))
    pg.click(c+' [data-c=enviar]'); pg.wait_for_timeout(1500)
    k=T['cortes_contratista']; print('enviado:', [(r['semana'], r['destajo'], r['mano_obra'], r['estado']) for r in k])
    if not k or k[0]['semana']!=lun.isoformat() or k[0]['destajo']!=15000 or k[0]['mano_obra']!=4500: errs.append('el corte no llegó a Recursos con destajo 15,000 y nómina 4,500')
    pg.click('#ctM [data-c=ant]'); pg.wait_for_timeout(500)
    print('semana anterior:', ' '.join(pg.inner_text(c+' .ct-n').split()))
    pg.fill(c+' [data-m=cant]','5'); pg.wait_for_timeout(200); pg.click(c+' [data-c=enviar]'); pg.wait_for_timeout(1500)
    k=T['cortes_contratista']; print('cortes:', [(r['semana'], r['destajo'], r['mano_obra']) for r in k])
    if len(k)!=2 or k[1]['destajo']!=2500: errs.append('el corte de la semana anterior no quedó con destajo 2,500')
    pg.click('#ctM [data-c=x]'); pg.wait_for_timeout(300)
    # ---------- Recursos › Pagos a contratistas ----------
    pg.evaluate("window.__recursosAbrir()"); pg.wait_for_timeout(1200)
    pg.click('#recM [data-t=pagos]'); pg.wait_for_timeout(1800)
    print('por decidir:', pg.locator('#recM [data-cid]').count())
    pg.click('#recM [data-pg=vista][data-v=anticipos]'); pg.wait_for_timeout(400)
    f='#recM form[data-pgform=anticipo]'
    pg.select_option(f+' select[name=obra_id]','o1'); pg.fill(f+' input[name=contratista]','Montajes del Centro'); pg.fill(f+' input[name=monto]','10000'); pg.fill(f+' input[name=por_semana]','2000')
    pg.click(f+' button[type=submit]'); pg.wait_for_timeout(2000)
    A=T['anticipos_contratista']; est=[b0 for b0 in T['bolsas'] if b0['tipo']=='estructura']
    print('anticipo:', [(a['monto'], a['modo'], a['por_semana'], a['estado']) for a in A], '· bolsa:', [b0['nombre'] for b0 in est], '· gasto:', [(m['estado'], m['monto']) for m in T['bolsa_movimientos'] if (m.get('ref') or '').startswith('anticipo:')])
    if not A or not est or not any((m.get('ref') or '').startswith('anticipo:') and m['estado']=='pagado' for m in T['bolsa_movimientos']): errs.append('el anticipo no salió de la bolsa de la estructura')
    pg.click('#recM [data-pg=vista][data-v=decidir]'); pg.wait_for_timeout(600)
    ka=[r for r in T['cortes_contratista'] if r['semana']==lunA.isoformat()][0]; kc='#recM [data-cid="%s"]' % ka['id']
    print('semana anterior, sugerido:', pg.input_value(kc+' [data-pgf=forma]'), pg.input_value(kc+' [data-pgf=amortiza]'), pg.inner_text(kc+' [data-pgv=apagar]'))
    if pg.input_value(kc+' [data-pgf=forma]')!='nomina' or pg.inner_text(kc+' [data-pgv=apagar]').split(' ')[0]!='$2,500.00': errs.append('la semana anterior debía sugerir nómina, descontar 2,000 del anticipo y pagar 2,500')
    pg.click(kc+' [data-pg=decidir]'); pg.wait_for_timeout(1500)
    print('decidido:', ka['estado'], ka['forma'], ka['a_pagar'], '· movimiento:', [(m['estado'], m['monto']) for m in T['bolsa_movimientos'] if m.get('ref')=='corte:'+ka['id']])
    pg.evaluate("window.__respuesta = 2000"); pg.click(kc+' [data-pg=pagar]'); pg.wait_for_timeout(1500)
    mv=[m for m in T['bolsa_movimientos'] if m.get('ref')=='corte:'+ka['id']]
    print('pago real:', ka['estado'], ka['pagado'], mv and (mv[0]['estado'], mv[0]['pagado']))
    if ka['estado']!='pagado' or float(ka['pagado'])!=2000 or not mv or mv[0]['estado']!='pagado': errs.append('no se registró el pago real de 2,000')
    kb=[r for r in T['cortes_contratista'] if r['semana']==lun.isoformat()][0]; kc='#recM [data-cid="%s"]' % kb['id']
    print('esta semana:', ' '.join(pg.inner_text(kc+' .pg-n').split()))
    pg.check(kc+' [data-pgf=saldo]'); pg.wait_for_timeout(200)
    print('con saldo anterior:', pg.inner_text(kc+' [data-pgv=apagar]'))
    if not pg.inner_text(kc+' [data-pgv=apagar]').startswith('$11,500.00'): errs.append('el pago de esta semana no descuenta el anticipo y el saldo en contra (esperado 11,500)')
    pg.click(kc+' [data-pg=decidir]'); pg.wait_for_timeout(1500)
    pg.evaluate("window.__respuesta = 11500"); pg.click(kc+' [data-pg=pagar]'); pg.wait_for_timeout(1500)
    pg.click('#recM [data-pg=vista][data-v=cuentas]'); pg.wait_for_timeout(500)
    t=' '.join(pg.inner_text('#recM .rc-body table').split()); print('saldo por contratista:', t[-200:])
    if '$17,500.00' not in t or '$13,500.00' not in t or '$6,000.00' not in t or '-$6,000.00' not in t: errs.append('el saldo del contratista no cuadra (ganado 17,500, pagado 13,500, por amortizar 6,000, saldo total -6,000)')
    # ---------- el cobro al causante se marca como cobrado en Bolsas ----------
    pg.click('#recM [data-t=bolsas]'); pg.wait_for_timeout(1500)
    co=[b0 for b0 in T['bolsas'] if b0['tipo']=='cobros'][0]
    pg.click('#recM tr[data-bid="%s"] [data-b=cuenta]' % co['id']); pg.wait_for_timeout(800)
    print('bolsa de cobros:', ' '.join(pg.inner_text('#recM .rc-kpis').split()))
    if '3,000.00' not in pg.inner_text('#recM .rc-kpis'): errs.append('la bolsa de cobros no muestra lo que está por cobrar')
    pg.evaluate("window.__respuesta = 2500"); pg.click('#recM tr[data-mid] [data-b=cobrar]'); pg.wait_for_timeout(1200)
    print('cobrado:', cb[0]['estado'], cb[0]['pagado'], '·', ' '.join(pg.inner_text('#recM .rc-kpis').split()))
    if cb[0]['estado']!='pagado' or float(cb[0]['pagado'])!=2500: errs.append('no se registró lo cobrado al causante')
    print('errors', errs)
