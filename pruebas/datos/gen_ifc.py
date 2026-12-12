# Genera una nave de acero IFC4 (mm): 2 filas de columnas, vigas de techo, largueros y contravientos
import math, sys
L=[]; n=[0]
def e(s): n[0]+=1; L.append(f"#{n[0]}={s};"); return f"#{n[0]}"
def pt(x,y,z): return e(f"IFCCARTESIANPOINT(({x:.1f},{y:.1f},{z:.1f}))")
def d(x,y,z): return e(f"IFCDIRECTION(({x:.6f},{y:.6f},{z:.6f}))")
gid=[0]
def guid(): gid[0]+=1; return "'"+("0"*22+str(gid[0]))[-22:]+"'"
o=pt(0,0,0); z=d(0,0,1); x=d(1,0,0)
wcs=e(f"IFCAXIS2PLACEMENT3D({o},{z},{x})")
ctx=e(f"IFCGEOMETRICREPRESENTATIONCONTEXT($,'Model',3,1.E-05,{wcs},$)")
u1=e("IFCSIUNIT(*,.LENGTHUNIT.,.MILLI.,.METRE.)"); u2=e("IFCSIUNIT(*,.PLANEANGLEUNIT.,$,.RADIAN.)")
ua=e(f"IFCUNITASSIGNMENT(({u1},{u2}))")
proj=e(f"IFCPROJECT({guid()},$,'Nave prueba',$,$,$,$,({ctx}),{ua})")
sitepl=e(f"IFCLOCALPLACEMENT($,{wcs})")
site=e(f"IFCSITE({guid()},$,'Sitio',$,$,{sitepl},$,$,.ELEMENT.,$,$,$,$,$)")
e(f"IFCRELAGGREGATES({guid()},$,$,$,{proj},({site}))")
prods=[]
prof_col=e(f"IFCISHAPEPROFILEDEF(.AREA.,'W12',$,300.,300.,12.,18.,$,$,$)")
prof_bm=e(f"IFCISHAPEPROFILEDEF(.AREA.,'W16',$,180.,400.,9.,14.,$,$,$)")
prof_br=e(f"IFCRECTANGLEPROFILEDEF(.AREA.,'R',$,80.,80.)")
def member(kind, p0, p1, prof, name):
    dx,dy,dz=[p1[i]-p0[i] for i in range(3)]; ln=math.sqrt(dx*dx+dy*dy+dz*dz)
    ax=(dx/ln,dy/ln,dz/ln)
    ref=(0,0,1) if abs(ax[2])<0.9 else (1,0,0)
    # refDirection perpendicular
    dot=sum(ref[i]*ax[i] for i in range(3)); r=[ref[i]-dot*ax[i] for i in range(3)]; rl=math.sqrt(sum(c*c for c in r)); r=[c/rl for c in r]
    pl=e(f"IFCAXIS2PLACEMENT3D({pt(*p0)},{d(*ax)},{d(*r)})")
    lp=e(f"IFCLOCALPLACEMENT({sitepl},{pl})")
    solid=e(f"IFCEXTRUDEDAREASOLID({prof},{e(f'IFCAXIS2PLACEMENT3D({pt(0,0,0)},$,$)')},{d(0,0,1)},{ln:.1f})")
    rep=e(f"IFCSHAPEREPRESENTATION({ctx},'Body','SweptSolid',({solid}))")
    ps=e(f"IFCPRODUCTDEFINITIONSHAPE($,$,({rep}))")
    t={'col':'IFCCOLUMN','bm':'IFCBEAM','br':'IFCMEMBER'}[kind]
    p=e(f"{t}({guid()},$,'{name}',$,$,{lp},{ps},'{name}',$)"); prods.append(p)
span=24000; bays=int(sys.argv[1]) if len(sys.argv)>1 else 8; bay=7000; H=9000; rise=2500
for b in range(bays+1):
    y=b*bay
    for i,xx in enumerate((0,span)):
        member('col',(xx,y,0),(xx,y,H),prof_col,f"C{b+1}{'AB'[i]}")
    member('bm',(0,y,H),(span/2,y,H+rise),prof_bm,f"V{b+1}A"); member('bm',(span/2,y,H+rise),(span,y,H),prof_bm,f"V{b+1}B")
for k in range(5):
    f=k/4
    for xx in (f*span/2, span-f*span/2):
        member('bm',(xx,0,H+f*rise+250),(xx,bays*bay,H+f*rise+250),prof_br,f"L{k}")
for xx in (0,span):
    member('br',(xx,0,0),(xx,bay,H),prof_br,"CV1"); member('br',(xx,bay,0),(xx,0,H),prof_br,"CV2")
e(f"IFCRELCONTAINEDINSPATIALSTRUCTURE({guid()},$,$,$,({','.join(prods)}),{site})")
hdr="ISO-10303-21;\nHEADER;FILE_DESCRIPTION(('ViewDefinition [CoordinationView]'),'2;1');FILE_NAME('nave.ifc','2026-12-10',(''),(''),'','','');FILE_SCHEMA(('IFC4'));ENDSEC;\nDATA;\n"
open(sys.argv[2] if len(sys.argv)>2 else '/home/claude/test/nave.ifc','w').write(hdr+"\n".join(L)+"\nENDSEC;\nEND-ISO-10303-21;\n")
print(len(prods),'piezas')
