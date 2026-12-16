# 👻 Fantasma en las sub-pestañas de Montaje (Destajos, Partidas, Álbum, Seguimiento, Incidencias): se activa y se desactiva,
# también después de cambiar de sub-pestaña varias veces
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1440,'height':900}, service_workers='block')
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    ctx.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    pg.evaluate("switchMainTab('montadas')"); pg.wait_for_timeout(1500)
    subs = [s_ for s_ in pg.evaluate("[...document.querySelectorAll('#mtSubBar [data-sub]')].map(b => b.dataset.sub)") if s_ != 'album']   # el álbum no tiene visor
    print('sub-pestañas:', subs)
    est = lambda: pg.evaluate("""(() => { const A = __mtViewerApi, ids = A.allIds(); let g = 0, s = 0, o = 0; ids.forEach(id => { const x = A.stateOf(id); if (!x) return; if (x.state === 2) g++; else if (x.state === 1) s++; else o++; });
      return { xray: !!(window.montajeState && window.montajeState.xray), boton: document.getElementById('btnGhostOthers').classList.contains('active-toggle'), fantasma: g, solido: s, oculto: o }; })()""")
    for ronda in range(2):
        for sname in subs:
            pg.click('#mtSubBar [data-sub=%s]' % sname); pg.wait_for_timeout(900)
            a = est()
            pg.evaluate("toggleGhostUnpainted()"); pg.wait_for_timeout(700); b1 = est()
            pg.evaluate("toggleGhostUnpainted()"); pg.wait_for_timeout(700); b2 = est()
            ok = (b1['xray'] != a['xray']) and (b2['xray'] == a['xray']) and (b1['fantasma'] != b2['fantasma'] or b1['xray'] == b2['xray'])
            print(ronda, sname, 'inicio', a, '\n     1er clic', b1, '\n     2o clic ', b2, '→', 'OK' if ok else 'FALLA')
    print('errors', errs)
