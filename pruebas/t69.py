# V04.46: motor mejorado de captura de remisiones (columnas de la tabla, marcas del modelo, correcciones de OCR, Excel)
import json
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1440,'height':900}, service_workers='block')
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    ctx.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    M=pg.evaluate("window.__marcasModelo()"); print('marcas del modelo:', len(M), M[:12])
    if 'C1A' not in M or 'V1B' not in M: errs.append('no se leyeron las marcas del modelo')
    def motor(t): return pg.evaluate("t => window.parseRemisionMotor(t).map(i => [i.mark, i.qty, i.notes])", t)
    # 1) tabla con encabezado: la cantidad sale de la columna CANT, no del número de partida
    T1="REMISION 1234   FECHA 12/12/2026\nPARTIDA  CANT  MARCA  DESCRIPCION  PESO\n1  3  C1A  COLUMNA IPR 12x6  1,250.5\n2  12  V1B  VIGA W8  800\nTOTAL  15  2,050.5\n"
    r=motor(T1); print('tabla:', r)
    if [x[:2] for x in r]!=[['C1A',3],['V1B',12]]: errs.append('la tabla no se leyó por columnas')
    # 2) error típico de OCR: «CIA» y «VIB» son C1A y V1B del modelo
    r=motor("2 PZAS CIA columna\n5  VIB\nENTREGO: JUAN PEREZ"); print('ocr:', r)
    if [x[:2] for x in r]!=[['C1A',2],['V1B',5]] or 'corregido' not in (r[0][2] or ''): errs.append('no se corrigieron las marcas leídas con error')
    # 3) marca que no está en el modelo: se captura pero se avisa
    r=motor("4 ZZ99 pieza extra"); print('fuera del modelo:', r)
    if not r or r[0][0]!='ZZ99' or 'No está en el modelo' not in r[0][2]: errs.append('no se avisó de la marca que no está en el modelo')
    # 4) Excel
    n0=pg.evaluate("window.remisionBlocks.length")
    pg.evaluate("""async () => { const X = await window.__lib('xlsx'); const ws = X.utils.aoa_to_sheet([['Remisión R-77'], ['No.', 'Cantidad', 'Marca', 'Descripción'], [1, 6, 'C1A', 'Columna'], [2, 2, 'C1B', 'Columna']]);
      const wb = X.utils.book_new(); X.utils.book_append_sheet(wb, ws, 'R'); const buf = X.write(wb, { type: 'array', bookType: 'xlsx' });
      const f = new File([buf], 'R-77.xlsx'); const dt = new DataTransfer(); dt.items.add(f); const inp = document.getElementById('remisionFileInput'); inp.files = dt.files; inp.dispatchEvent(new Event('change')); }""")
    pg.wait_for_timeout(2500)
    B=pg.evaluate("window.remisionBlocks.slice(%d).map(b => [b.name, b.items.map(i => [i.mark, i.qty])])" % n0); print('excel:', B)
    if not B or B[0][0]!='R-77' or B[0][1]!=[['C1A',6],['C1B',2]]: errs.append('no se leyó la remisión de Excel')
    b.close()
print('errors', errs)
