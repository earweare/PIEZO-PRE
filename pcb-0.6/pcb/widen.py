#!/usr/bin/python3
import pcbnew as p
from pathlib import Path
D=Path(__file__).parent
b=p.LoadBoard(str(D/'PIEZO-PRE-0.6-PRO.kicad_pcb'))
cnt={}
for t in b.GetTracks():
 if isinstance(t,p.PCB_VIA):continue
 n=t.GetNetname().lstrip('/')
 if n in ('RAW_P','RAW_N','STAR') and p.ToMM(t.GetLength())>=.8:
  t.SetWidth(p.FromMM(.30));cnt[n]=cnt.get(n,0)+1
 # Long supply trunk segments outside local regulator and opamp areas; preserve
 # F.Cu force/sense fanouts. Only widen on routing layers other than front.
 elif n in ('A_VP','A_VN','B_VP','B_VN') and t.GetLayer()!=p.F_Cu and p.ToMM(t.GetLength())>=2.0:
  t.SetWidth(p.FromMM(.25));cnt[n]=cnt.get(n,0)+1
p.SaveBoard(str(D/'PIEZO-PRE-0.6-PRO.kicad_pcb'),b)
print(cnt)
