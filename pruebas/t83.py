# V04.55: tema «Windows 10 · vidrio con degradado» elegible y guardado por usuario (local y nube); el visor 3D no se tiñe
import json
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
NUBE={}
_h=handle
def handle(route, req):
    if '/rest/v1/espacios_trabajo' in req.url:
        if req.method=='POST':
            d=json.loads(req.post_data); d=d[0] if isinstance(d,list) else d; NUBE[d['clave']]=d
            return route.fulfill(status=201, body='[]', content_type='application/json')
        m=re.search(r'clave=eq\.([^&]+)', req.url); import urllib.parse as up; k=up.unquote(m.group(1)) if m else None
        r=NUBE.get(k); obj='pgrst.object' in req.headers.get('accept','')
        if obj: return route.fulfill(status=200 if r else 406, body=json.dumps({"datos":r['datos']} if r else {"code":"PGRST116"}), content_type='application/json')
        return route.fulfill(status=200, body=json.dumps([{"datos":r['datos']}] if r else []), content_type='application/json')
    return _h(route, req)
MIRA="""(()=>{const g=s=>{const e=document.querySelector(s);return e?getComputedStyle(e):null};
 const b=g('body'), v=g('#viewerStage .viewer-canvas-wrap'), x=g('.xp-group');
 return {tema:document.documentElement.getAttribute('data-theme'), fondo:b.backgroundImage.slice(0,40), fijo:b.backgroundAttachment,
   visor:v&&v.backgroundColor, grupo:x&&x.backgroundImage.slice(0,30)+' | '+x.backgroundColor}})()"""
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1600,'height':900})
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    ctx.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    nombres=pg.evaluate("(()=>{window.__themeToggle && __themeToggle(new MouseEvent('click')); return [...document.querySelectorAll('#themePop .th-item')].map(e=>e.dataset.id)})()")
    print('temas en el menú:', nombres)
    if 'win10vidrio' not in nombres: errs.append('el tema de vidrio no aparece en el menú')
    pg.evaluate("__themeSet('win10vidrio')"); pg.wait_for_timeout(800)
    m=pg.evaluate(MIRA); print('con vidrio:', m)
    if m['tema']!='win10vidrio': errs.append('no se puso el tema de vidrio')
    if 'gradient' not in m['fondo'] or m['fijo']!='fixed': errs.append('el fondo no es el degradado fijo')
    if m['visor'] not in ('rgb(241, 245, 249)',): errs.append('el visor 3D quedó teñido: %s' % m['visor'])
    if not m['grupo'] or 'gradient' not in m['grupo']: errs.append('los paneles no son de vidrio: %s' % m['grupo'])
    pg.evaluate("__darkToggle()"); pg.wait_for_timeout(600); md=pg.evaluate(MIRA); print('oscuro:', md)
    import re as _re
    cv=[float(x) for x in _re.findall(r'[\d.]+', md['visor'] or '')]
    if len(cv)!=3 or sum(cv)>120: errs.append('en oscuro el visor no quedó oscuro y sólido: %s' % md['visor'])
    pg.evaluate("__darkToggle()"); pg.wait_for_timeout(600)
    pg.wait_for_timeout(2000)
    nube={k:v['datos'] for k,v in NUBE.items() if k.startswith('mttema:')}; print('en la nube:', nube)
    if not any(v.get('tema')=='win10vidrio' for v in nube.values()): errs.append('el tema no se guardó en la nube')
    # otra computadora: el navegador trae otro tema y nada de este usuario; al entrar se pone el suyo
    pg.evaluate("Object.keys(localStorage).filter(k=>k.startsWith('mttema:')).forEach(k=>localStorage.removeItem(k)); localStorage.setItem('plat_theme','obra')")
    pg.reload(); pg.wait_for_timeout(2500)
    if pg.is_visible('#clEmail'):
        pg.fill('#clEmail','x@x.mx'); pg.fill('#clPass','123456'); pg.click('#clFormLogin button[type=submit]'); pg.wait_for_timeout(2500)
    pg.wait_for_timeout(5000)
    t=pg.evaluate("document.documentElement.getAttribute('data-theme')"); print('tras volver a entrar:', t)
    if t!='win10vidrio': errs.append('al volver a entrar no se trajo el tema de la nube (%s)' % t)
    # cambiar a otro tema también se guarda
    pg.evaluate("__themeSet('win11')"); pg.wait_for_timeout(2000)
    nube={k:v['datos'] for k,v in NUBE.items() if k.startswith('mttema:')}; print('tras cambiar:', nube)
    if not any(v.get('tema')=='win11' for v in nube.values()): errs.append('el cambio de tema no se guardó')
    print('errors', errs)
