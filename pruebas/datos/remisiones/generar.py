from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
def rem(fn, folio, filas, paginas=1):
    c=canvas.Canvas(fn, pagesize=letter); W,H=letter
    per=max(1,(len(filas)+paginas-1)//paginas)
    for pg in range(paginas):
        c.setFont('Helvetica-Bold',14); c.drawString(40,H-50,'ACEROS DEL CENTRO S.A. DE C.V.')
        c.setFont('Helvetica',9)
        c.drawString(40,H-68,'Calle 5 de Mayo 120, Col. Centro C.P. 72000 Puebla, Pue.  Tel 222 100 2020')
        c.drawString(400,H-50,'REMISION No. %s'%folio); c.drawString(400,H-64,'FECHA: 14/12/2026')
        c.drawString(40,H-90,'CLIENTE: CONSTRUCTORA EJEMPLO   OBRA: NAVE 1 EST 1   PEDIDO 4512')
        c.drawString(40,H-104,'CHOFER: J. PEREZ   PLACAS: ABC-12-34   CAMION 3')
        y=H-140; xs=[40,90,150,330,470]
        c.setFont('Helvetica-Bold',9)
        for x,t in zip(xs,['PARTIDA','CANT.','MARCA','DESCRIPCION','PESO KG']): c.drawString(x,y,t)
        c.setFont('Helvetica',9); y-=16
        for k,(q,m,d,p) in enumerate(filas[pg*per:(pg+1)*per]):
            c.drawString(xs[0],y,str(pg*per+k+1)); c.drawRightString(xs[1]+20,y,q); c.drawString(xs[2],y,m)
            if d: c.drawString(xs[3],y,d)
            c.drawRightString(xs[4]+40,y,p); y-=14
        if pg==paginas-1:
            c.setFont('Helvetica-Bold',9); c.drawString(xs[2],y-6,'TOTAL'); c.drawRightString(xs[1]+20,y-6,str(sum(int(float(f[0])) for f in filas))); c.drawRightString(xs[4]+40,y-6,'5230.5')
            c.setFont('Helvetica',9)
            c.drawString(40,y-40,'OBSERVACIONES: SE ENTREGAN 2 C1 PENDIENTES EN SIGUIENTE EMBARQUE, V1 12 PZAS EN PATIO')
            c.drawString(40,y-56,'RECIBIO: ______________   ENTREGO: ______________   HOJA 1 DE 1')
        c.showPage()
    c.save()
rem('pruebas/datos/remisiones/R-01.pdf','001',[('4','C1','COLUMNA HSS 6X6','1250.0'),('3.00','V1','VIGA W12X26','890.5')])
rem('pruebas/datos/remisiones/R-02.pdf','002',[('4','C1','','1250.0')])
rem('pruebas/datos/remisiones/R-03.pdf','003',[('2','C1','COLUMNA HSS 6X6','625.0'),('1','V1','VIGA W12X26 L=6000','296.8')],paginas=2)
