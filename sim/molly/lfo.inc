* --- VELOCITA' (0..1): partitore sulla base di Q4, riferimento Q3 a 4,5 uA
Rv1 vdd velw {10k*vel+1}
Rv2 velw 0 {10k*(1-vel)+1}
* valori presi da FLETCHER e AEROL (2026-12-24): meno tipi di pezzo da comprare
Rv3 velw velx 51k
Rv3b velx velb 8.2k
Rv4 velb vmid 1k
Rv5 vdd velb 100k
Cv velb vmid 10n
Q3 lref vmid le QT
Rl1 lref 0 1Meg
Cl1 lref ldrv 1n
Xu4a vmid lref vdd 0 ldrv TLC2272S
Rl2 ldrv le 1k
Q4 ramp velb le QT
* --- rampa: 220 nF film, TLC555 come reset
Ct ramp 0 100n
Ctb ramp 0 100n
Rd ldis ramp 47
Rth ramp lthr 100k
Dth lthr vdd D1N4148
Xt1 ramp lthr lcont ldis lout vdd T555
Rc1 vmid lcont 1k
Cc1 lcont 0 100n
* RIPARTI: pulsante fra +9 V e rpa
Srip vdd rpb gr 0 SGEN
Vgr gr 0 PULSE(0 1 {trip} 1u 1u 0.1 1e6)
Rrp1 rpb rpa 1k
Rrp2 rpa 0 1Meg
Crp rpa lthr 1n
* --- quattro onde, +-1,5 V attorno a VMID
Xu4b ramp sawn vdd 0 saw TLC2272S
Rs1 sawn sawx 20k
Rs1b sawx 0 10k
Rs2 saw sawn 10k
Rr1 saw rn 20k
Rr2 hw rn 20k
Dr1 ro hw D1N4148
Dr2 rn ro D1N4148
Xu5a vmid rn vdd 0 ro TLC2272S
Rr3 saw tn 20k
Rr4 hw tn 10k
Rr5 tn trxmez 100k
Rr5c trxmez trx 10k
Rr5b trx 0 10k
Rr6 tn trimez 20k
Rr6b trimez tri 20k
Xu5b vmid tn vdd 0 tri TLC2272S
Rq1 saw sqp 10k
Rq2 sqp sqo 1Meg
Xu6a sqp vmid vdd 0 sqo TLC2272S
Rq3 sqo sqr 10k
Rq4 sqr vmid 5.1k
Rn1 tri snd 10k
Rn2 snd snx 5.1k
Dn1 snx vmid D1N4148
Dn2 vmid snx D1N4148
Xu6b snd snn vdd 0 sin TLC2272S
Rn3 snn snnmez 10k
Rn3b snnmez vmid 2.7k
Rn4 sin snn 10k
* --- ONDA (0 tri, 1 sega, 2 quadra, 3 seno) e INVERTI (1 = chiuso)
Ro1 tri wsel {if(onda==0,0.1,1e9)}
Ro2 saw wsel {if(onda==1,0.1,1e9)}
Ro3 sqr wsel {if(onda==2,0.1,1e9)}
Ro4 sin wsel {if(onda==3,0.1,1e9)}
Rw wsel vmid 1Meg
Ri1 wsel invn 100k
Ri2 invn lfo 100k
Ri3 wsel invp 100k
Ri4 invp vmid {if(inv==1,0.1,1e9)}
Xu7a invp invn vdd 0 lfo TLC2272S
