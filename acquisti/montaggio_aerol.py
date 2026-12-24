#!/usr/bin/env python3
"""Montaggio in fabbrica (JLCPCB Economic, minimo 2 copie) delle 15 schede dell'AEROL: una a una o in 4 pannelli 200 x 200.
Conta i tipi «Extended» (3,07 $ l'uno per ordine) dalle distinte. Uso, dalla radice: python3 acquisti/montaggio_aerol.py"""
import csv, json, re
def nv(v): return re.sub(r'(\d+)([kM])(\d+)',r'\1.\3\2',v)
def nf(f): return re.sub(r'^(C|R|L)_(\d{4}).*',r'\1_\2',f).split('_3.9')[0]
PR={(v,f):(p,b) for q,v,f,p,b in json.load(open('acquisti/prezzi-aerol-2026-12-24.json'))}
PINS=lambda f:(2 if re.search('_0805|_1206|_1812|D_S|LED_0805',f) else int(re.search(r'SOIC-(\d+)',f)[1]) if 'SOIC' in f else 3 if 'SOT-23' in f or 'TO-252' in f else 0)
def bom(b):
    o={}
    for r in csv.DictReader(open(f'preamp/pcb/{b}/bom.csv'),delimiter=';'):
        for ref in r['riferimenti'].split(): o[ref]=(nv(r['valore']),nf(r['impronta']))
    return o
V={};h=None
for l in csv.reader(open('preamp/montaggio.csv'),delimiter=';'):
    if not l: continue
    if l[0]=='pezzo': h=l[1:]; [V.setdefault(x,{}) for x in h]; continue
    for x,v in zip(h,l[1:]): V[x][l[0]]=nv(v)
B={}
for n,m in V.items():
    x=dict(bom('taglio' if 'TAGLIO' in n else 'cella-eq'))
    for r,v in m.items():
        if v=='NON MONTARE': x.pop(r,None)
        elif r in x: x[r]=(v,x[r][1])
    B[n]=x
for b in 'kill growl nastro io led alim'.split(): B[b.upper()]=bom(b)
def info(boards):
    types=set();pts=0;cost=0;miss=set()
    for b in boards:
        for v,f in B[b].values():
            if not PINS(f): continue
            pts+=PINS(f);types.add((v,f));p=PR.get((v,f))
            if p and p[0]: cost+=p[0]
            else: miss.add((v,f))
    ext={t for t in types if not (PR.get(t) and PR[t][1])}
    return pts,types,ext,cost,miss
def ordine(boards,panel,copie=2):
    pts,ty,ext,c,miss=info(boards)
    return 8.18*(len(boards) if panel else 1)+1.53+.45+copie*pts*.0016+3.07*len(ext)+copie*c,len(ext),c,miss
print('A singole:',round(sum(ordine([b],0)[0] for b in B)),'$; tipi pagati',sum(ordine([b],0)[1] for b in B))
P=[[f for f in B if 'TAGLIO' in f],[f for f in B if 'EQ' in f][:4],['EQ SUPER','KILL','GROWL','NASTRO'],['IO','LED','ALIM']]
tot=0
for p in P:
    o=ordine(p,1);tot+=o[0];print(p,round(o[0]),'ext',o[1],'pezzi 1 copia',round(o[2],1),'senza prezzo',o[3])
print('C pannelli',round(tot))
al=info(list(B));e=al[2];print('ext in tutto',len(e),'resistenze',sum(f=='R_0805' for v,f in e),'0.1%',sum('0.1%' in v for v,f in e),'cond',sum(f[:2]=='C_' for v,f in e)); print('punti',al[0],'costo pezzi 1 copia',round(al[3],1))

uno = sum(sum(f == "R_0805" and "0.1%" not in v for v, f in info(p)[2]) for p in P)
print("resistenze 1 % rare pagate nei 4 pannelli:", uno, "->", round(uno * 3.07), "$; allo 0,1 %:", sum(sum("0.1%" in v for v, f in info(p)[2]) for p in P))
