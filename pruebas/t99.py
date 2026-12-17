# V04.83: dos entornos con el mismo archivo: raíz = autorizada (montaje70), beta/ = pruebas (montaje70-pruebas) con aviso visible
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
import filecmp
if not filecmp.cmp('index.html','beta/index.html', shallow=False): print('(aviso) beta/index.html difiere de la raíz: hay cambios sin publicar')
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    for ruta, ref, aviso in [('index.html','hclixocfikqfidduymwc',False), ('beta/index.html','fvecdinnaluwlxcihvhj',True), ('beta/','fvecdinnaluwlxcihvhj',True)]:
        ctx=b.new_context(viewport={'width':1300,'height':800}, service_workers='block')
        pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        hosts=set(); pg.on('request', lambda r: hosts.add(r.url.split('/')[2]) if 'supabase.co' in r.url else None)
        ctx.route('**/*', handle)
        pg.goto('http://localhost:8766/'+ruta); pg.wait_for_timeout(1500)
        pg.fill('#clEmail','x@x.mx'); pg.fill('#clPass','123456'); pg.click('#clFormLogin button[type=submit]'); pg.wait_for_timeout(2500)
        ent=pg.evaluate("window.__ENTORNO"); hay=pg.locator('#entornoPruebas').count()>0; tit=pg.title()
        vend=pg.evaluate("typeof window.supabase")
        print(ruta, ent, sorted(hosts), 'aviso' if hay else '-', tit[:30], vend)
        if not any(ref in h for h in hosts): errs.append(ruta+': no usa la base '+ref)
        if any(('hclixocfikqfidduymwc' if aviso else 'fvecdinnaluwlxcihvhj') in h for h in hosts): errs.append(ruta+': toca la base del otro entorno')
        if hay!=aviso: errs.append(ruta+': aviso de pruebas incorrecto')
        if vend!='object': errs.append(ruta+': no cargó las librerías (vendor)')
        ctx.close()
    b.close()
print('errors', errs)
