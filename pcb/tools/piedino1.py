"""Dove sta il piedino 1 di ogni pezzo con un verso, su un pannello dell AEROL: si confronta a occhio con l anteprima di JLCPCB.
Uso: python3 pcb/tools/piedino1.py taglio|eq|misto|nastro-alim   (sx/dx, su/giu rispetto al centro del pezzo)"""
import sys,math,csv
sys.path.insert(0,'pcb/tools')
from sexpr import parse
pan=sys.argv[1]
bom={x for r in csv.DictReader(open(f'preamp/fabbrica/{pan}/bom-jlc.csv')) for x in r['Designator'].split(',')}
for e in parse(open(f'preamp/fabbrica/{pan}/{pan}.kicad_pcb').read()):
    if not(isinstance(e,list) and e[0]=='footprint'): continue
    L=[x for x in e if isinstance(x,list)]
    ref=next(x[2] for x in L if x[0]=='property' and x[1]=='Reference')
    fp=e[1].split(':')[-1]
    if fp.startswith(('R_','C_','Mount','PinH','TestP','L_')): continue
    at=[float(z) for z in next(x for x in L if x[0]=='at')[1:]]+[0.]
    r=math.radians(at[2]);P=[]
    for p in L:
        if p[0]=='pad' and p[1]:
            q={z[0]:z[1:] for z in p if isinstance(z,list)};x,y=float(q['at'][0]),float(q['at'][1])
            P.append((p[1],at[0]+x*math.cos(r)+y*math.sin(r),at[1]-x*math.sin(r)+y*math.cos(r),q.get('net',[''])[-1]))
    a=next((p for p in P if p[0]=='1'),P[0]);cx=(min(p[1] for p in P)+max(p[1] for p in P))/2;cy=(min(p[2] for p in P)+max(p[2] for p in P))/2
    dx,dy=a[1]-cx,a[2]-cy
    print('%-5s %-20s (%.0f,%.0f) p1 %s%s'%(ref,fp[:20],cx,cy,'sx' if dx<-.3 else 'dx' if dx>.3 else '',' su' if dy<-.3 else ' giù' if dy>.3 else ''))
