* PITCH, somma, esponenziale e TLC555 della voce (0,65 V per ottava). L'ingresso dell'LFO sta nel netlist.
* --- PROFONDITA' e PITCH, somma (0,65 V per ottava, verso opposto)
Rp4 vdd pitw {10k*(1-pit)+1}
Rp5 pitw 0 {10k*pit+1}
Rp6 pitw sumn 100k
Rp7 sumn cvmez 20k
Rp7b cvmez cv 20k
Cp7 sumn cv 10n
Xu7b vmid sumn vdd 0 cv TLC2272S
Rb1 cv pitx 20k
Rb1b pitx pitb 15k
Rb2 pitb vmid 1k
* --- voce: Q1 riferimento, Q2 corrente, TLC555 al doppio, CD4013 per la quadra
Q1 vref1 vmid ve QT
Rk1 vref1 0 {690k+tara}
Ck1 vref1 vdrv 1n
Xu8a vmid vref1 vdd 0 vdrv TLC2272S
Rk2 vdrv ve 1k
Q2 vcap pitb ve QT
Cv2 vcap 0 2.2n
Rvd vdis vcap 1k
Xt2 vcap vcap vcont vdis clk vdd T555
Rvc vmid vcont 1k
Cvc vcont 0 100n
