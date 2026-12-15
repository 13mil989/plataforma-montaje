# V04.47: contratista extra de apoyo con destajo propio; si su destajo sale menor a su nómina, la diferencia es pérdida y sale de la bolsa de pérdidas de la obra (no del principal ni en su contra)
src63=open('pruebas/t63.py').read().split('hoy=datetime.date.today()')[0]
exec(src63)
REC.append({"id":"c2","clave":"CON-02","nombre":"Grúas Apoyo","tipo":"contratista","costo":5,"unidad_costo":"kg","activo":True,"moneda":"MXN","contratista_id":None})
REC.append({"id":"p2","clave":"PER-02","nombre":"Luis Gómez","puesto":"Ayudante","tipo":"persona","costo":900,"unidad_costo":"dia","activo":True,"moneda":"MXN","contratista_id":"c2"})
T['bolsas'].append({'id':'bE','obra_id':'o1','nombre':'Estructura · Palenque Tlaxcala','origen':'','tipo':'estructura','monto_inicial':100000,'activa':True,'creado_en':'2026-12-15T09:00:00Z'})
hoy=datetime.date.today(); lun=hoy-datetime.timedelta(days=hoy.weekday())
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1440,'height':900}, service_workers='block')
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    ctx.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    pg.evaluate("window.__dlg.pedir = async function (m, d) { return window.__respuesta != null ? String(window.__respuesta) : d; }")
    pg.evaluate("switchMainTab('montadas')"); pg.wait_for_timeout(800)
    pg.evaluate("""(function(){ var m=window.montajeState.mounted, h=%s;
      m.set('z1',{uid:'z1',ids:[%d],mark:'C1',weightKg:3000,date:h}); m.set('z2',{uid:'z2',ids:[%d],mark:'C2',weightKg:500,date:h});
      __destajos().list.push({id:'djA',nombre:'Destajo principal',color:'#2563EB',contratista:'Montajes del Centro',corte:h,precioKg:5,notas:'',estado:'borrador',items:[{uid:'z1',ids:[%d],mark:'C1',weightKg:3000}]});
      __destajos().list.push({id:'djB',nombre:'Destajo de apoyo',color:'#EA580C',contratista:'Grúas Apoyo',corte:h,precioKg:5,notas:'',estado:'borrador',items:[{uid:'z2',ids:[%d],mark:'C2',weightKg:500}]}); })()""" % (json.dumps(hoy.isoformat()), cols[0], cols[1], cols[0], cols[1]))
    pg.click('#mtSubBar [data-sub=destajos]'); pg.wait_for_timeout(1200)
    sel='#djSide [data-dj="djB"] select[data-f=apoyaA]'
    print('opciones de apoyo:', pg.evaluate("[...document.querySelectorAll('%s option')].map(o=>o.textContent)" % sel))
    pg.select_option(sel, 'Montajes del Centro'); pg.wait_for_timeout(600)
    print('destajo de apoyo:', pg.evaluate("__destajos().list[1].apoyaA"), '·', ' '.join(pg.inner_text('#djSide [data-dj="djB"] .dj-sum').split()))
    if pg.evaluate("__destajos().list[1].apoyaA")!='Montajes del Centro': errs.append('no se guardó a quién apoya')
    if 'Apoyo de Montajes del Centro' not in pg.inner_text('#djSide [data-dj="djB"]'): errs.append('el destajo no muestra que es de apoyo')
    if pg.locator('#djSide [data-dj="djA"] select[data-f=apoyaA] option', has_text='Grúas Apoyo').count()!=0: errs.append('un contratista de apoyo no debe aparecer como principal a quien apoyar')
    # ---------- corte semanal ----------
    pg.click('#djCorte'); pg.wait_for_timeout(1500)
    c='#ctM [data-ct="Grúas Apoyo"]'
    pg.fill(c+' [data-m=cant]','5'); pg.wait_for_timeout(300)
    t=' '.join(pg.inner_text(c).split()); print('corte del apoyo:', t[:330])
    if 'Apoyo de Montajes del Centro' not in t or 'Pérdida de la semana: $2,000.00' not in t: errs.append('el corte no marca la pérdida de 2,000 del apoyo')
    if 'Pérdida' in pg.inner_text('#ctM [data-ct="Montajes del Centro"]'): errs.append('el principal no debe mostrar pérdida')
    pg.click(c+' [data-c=enviar]'); pg.wait_for_timeout(1500)
    k=[r for r in T['cortes_contratista'] if r['contratista']=='Grúas Apoyo']; print('enviado:', [(r['destajo'], r['mano_obra'], r.get('apoyo_de'), r.get('perdida')) for r in k])
    if not k or k[0].get('apoyo_de')!='Montajes del Centro' or k[0].get('perdida')!=2000: errs.append('el corte no llegó a Recursos como apoyo con pérdida 2,000')
    pg.click('#ctM [data-c=x]'); pg.wait_for_timeout(300)
    # ---------- Recursos decide por nómina ----------
    pg.evaluate("window.__recursosAbrir()"); pg.wait_for_timeout(1200)
    pg.click('#recM [data-t=pagos]'); pg.wait_for_timeout(1800)
    kc='#recM [data-cid="%s"]' % k[0]['id']
    print('tarjeta:', ' '.join(pg.inner_text(kc).split())[:420])
    print('a pagar:', pg.inner_text(kc+' [data-pgv=apagar]'))
    if pg.input_value(kc+' [data-pgf=forma]')!='nomina' or '$2,500.00 de la bolsa elegida y $2,000.00 de pérdidas' not in pg.inner_text(kc+' [data-pgv=apagar]'): errs.append('no se reparte el pago: 2,500 de la estructura y 2,000 de pérdidas')
    pg.click(kc+' [data-pg=decidir]'); pg.wait_for_timeout(1800)
    bp=[b0 for b0 in T['bolsas'] if b0['tipo']=='perdidas']; mv={(m.get('ref') or '').split(':')[0]: m for m in T['bolsa_movimientos'] if (m.get('ref') or '').endswith(k[0]['id'])}
    print('bolsa de pérdidas:', [b0['nombre'] for b0 in bp], '· movimientos:', {r: (m['bolsa_id'], m['monto'], m['estado']) for r, m in mv.items()}, '· corte:', k[0]['estado'], k[0].get('perdida'))
    if not bp or 'perdida' not in mv or mv['perdida']['monto']!=2000 or mv['perdida']['bolsa_id']!=bp[0]['id']: errs.append('la pérdida no salió de la bolsa de pérdidas')
    if 'corte' not in mv or mv['corte']['monto']!=2500 or mv['corte']['bolsa_id']!='bE': errs.append('lo demás no salió de la bolsa de la estructura (2,500)')
    pg.evaluate("window.__respuesta = 4500"); pg.click(kc+' [data-pg=pagar]'); pg.wait_for_timeout(1500)
    print('pagado:', {r: (m['estado'], m.get('pagado')) for r, m in mv.items()})
    if mv.get('perdida', {}).get('pagado')!=2000 or mv.get('corte', {}).get('pagado')!=2500: errs.append('el pago real no se repartió entre las dos bolsas')
    pg.click('#recM [data-pg=vista][data-v=cuentas]'); pg.wait_for_timeout(500)
    row=pg.locator('#recM .rc-body table tr', has_text='Grúas Apoyo'); t=' '.join(row.inner_text().split()); print('cuenta del apoyo:', t)
    if '$2,000.00' not in t or 'en contra' in t: errs.append('la pérdida quedó en contra del contratista de apoyo')
    b.close()
print('errors', errs)
