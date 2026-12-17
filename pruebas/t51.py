# Sesión que termina mientras se trabaja: se avisa, se conserva lo capturado y se pide entrar de nuevo
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1280,'height':860})
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('dialog', lambda d: d.accept())
    ctx.route('**/*', handle); login(pg); abrir(pg)
    pg.evaluate("window.mtClearSeq()")
    p2=ctx.new_page(); p2.on('dialog', lambda d: d.accept()); p2.goto('http://localhost:8766/beta/index.html'); p2.wait_for_timeout(4000)
    p2.evaluate("document.getElementById('clLogout').click()"); p2.wait_for_timeout(2500)
    pg.wait_for_timeout(1500)
    print('pantalla de entrada visible:', pg.evaluate("document.getElementById('cloudGate').classList.contains('on')"))
    print('mensaje:', pg.evaluate("document.getElementById('clGateMsg').textContent"))
    print('errors', errs)
