#!/usr/bin/env python3
"""Independent result checks and historical regression. Run from this directory or pass original CSV."""
import json,csv,math,sys
from pathlib import Path
import numpy as np
from model import pure,mudhar,pro,F,Ffull,metric
D=Path(__file__).parent
d=json.loads((D/'data.json').read_text());m=d['metrics']
assert len(m)==7975
assert all(len(a)==57 and np.isfinite(a).all() for a in m.values())
# 49 curves + 8 metrics, both architectures integrated on same frequency range.
assert len(d['frequencies'])==49
def M(*v):return m['|'.join(map(str,v))]
# capacitor-dependent response, source gain vs cc, charge isolation
assert M('M',1,100)[1]<M('M',10,100)[1]<M('M',100,100)[1]
assert M('P',.1,2000,20,100,4700)[0]<M('P',.1,0,20,100,4700)[0]-20
assert abs(M('Q',.1,2000,20,.1,470)[0]-M('Q',.1,0,20,.1,470)[0])<.2
assert M('Q',100,100,20,47,47)[2]<-5
assert M('P',10,100,20,10,1000)[4]<M('P',10,100,20,10,4700)[4]
assert M('V',10,100,20,10)[6]>M('P',10,100,20,10,4700)[6]
# Independent analytic: ideal V divider Cp/(Cp+Cc) and RC corner. Compare PURE amplitude
cp=10e-9;cc=100e-12;rb=10e6
ideal_20=(20*math.log10(abs(1j*2*math.pi*20*cp/(1/rb+1j*2*math.pi*20*(cp+cc)))) - 20*math.log10(abs(1j*2*math.pi*1000*cp/(1/rb+1j*2*math.pi*1000*(cp+cc)))))
assert abs(M('P',10,100,20,10,4700)[1]-ideal_20)<.002
# 0.6 reference table match (same topology, same component options); integration grids differ slightly.
if len(sys.argv)>1:
 rows=list(csv.DictReader(open(sys.argv[1])));n=0;worst=[0,0,0]
 for r in rows:
  if float(r['rail_V'])!=12 or r['load_type']!='TRS' or float(r['load_ohm'])!=10000:continue
  p=float(r['Cp_nF']);c=float(r['Cc_pF']);g=float(r['gain_dB']);s=float(r['setting'])
  def norm(x):return int(x) if int(x)==x else x
  p,c,g,s=map(norm,(p,c,g,s))
  k='|'.join(map(str,('V',p,c,g,s) if r['mode']=='V' else ('Q',p,c,g,s,47)))
  if k not in m:continue
  a=m[k];diff=[abs(a[0]-float(r['gain_1k_db'])),abs(a[1]-float(r['delta20_dB'])),abs(a[4]-float(r['ein_uVrms']))]
  worst=[max(x,y) for x,y in zip(worst,diff)];n+=1
 assert n>100 and worst[0]<.001 and worst[1]<.001 and worst[2]<.03,(n,worst)
 print(f'Historical 0.6: {n} common cases; max differences gain {worst[0]:.6f} dB, 20Hz {worst[1]:.6f} dB, EIN {worst[2]:.6f} µV')
print('7975 valid records; physical trend tests and independent RC formula PASS')
