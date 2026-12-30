#!/usr/bin/env python3
"""Small-signal comparison; no transient/diode nonlinear or stability/THD model.
External symmetrical rails: headroom deliberately conservative after DC offsets.
"""
import numpy as np, itertools, json,csv,math
from pathlib import Path
from model import Circuit, fit_white_corner, vnoise_opa, db, mudhar, metric, F, Ffull, Fplot, CAPS, CABLE
D=Path(__file__).parent
GAINS=[0,10,20,30]
RB=[.33,1,5.1,10,22]
RAILS=[9,12,15]
LOADS=[2000,10000,100000]
KINDS=['BJT','FET','DIRECT']
# Conservative scenario, not datasheet guarantees. Bias headroom uses 25C device maximum plus leakage allowance.
# Separate hot/humidity qualification required. Rails are measured at IC, not at power supply.
def offset(kind,rb,g):
 rf={0:0,10:2150,20:9090,30:30100}[g]
 # model clamp leakage / dirty board as 1 nA stress condition (not measured)
 bias=.8e-6 if kind=='BJT' else 20e-12
 dc_gain=10**(g/20) if kind=='DIRECT' else 1
 return ((bias+1e-9)*rb*1e6+(.004 if kind=='BJT' else .001))*dc_gain + bias*rf
class Model(Circuit):
 def amplifier(self,p,m,o,kind):
  if kind=='BJT':
   A=1e5/(1+self.w/(2*np.pi*120));en=fit_white_corner(self.f,8e-9,5e-9);inn=fit_white_corner(self.f,2.7e-12,.7e-12)
  else:
   A=1e6/(1+self.w/(2*np.pi*53));en=vnoise_opa(self.f);inn=6e-15
  for x in [p,m]:self.noise.append(self.cur(x,'0',inn))
  i=self.n[o];self.A[:,i,:]=0;self.A[:,i,i]=1/A;self.A[:,i,self.n[p]]-=1;self.A[:,i,self.n[m]]+=1
  self.sig[:,i]=0
  for x in self.noise:x[:,i]=0
  v=np.zeros_like(self.sig);v[:,i]=en;self.noise.append(v)
def calc(kind,cp,cc,rb,g,load):
 direct=kind=='DIRECT'
 names=['pz','in','fb','out','tip','ring']
 if not direct:
  names+=['xt','xr']
  if g:names+=['cg']
 c=Model(Ffull,names)
 c.C('pz','0',(cp*1000+cc+16)*1e-12)
 c.sig+=c.cur('pz','0',c.w*cp*1e-9)
 c.R('pz','in',4700);c.R('in','0',rb*1e6)
 c.C('in','0',17e-12)
 c.C('in','fb',9.1e-12 if kind!='BJT' else 4e-12) # BJT cap is allowance, not TI guaranteed value
 if g:
  c.R('out','fb',{10:2150,20:9090,30:30100}[g])
  if direct:c.R('fb','0',1000)
  else:c.R('fb','cg',1000);c.C('cg','0',100e-6)
 if direct:
  c.R('out','tip',100);c.R('0','ring',100)
 else:
  c.R('out','xt',100);c.C('xt','tip',47e-6)
  c.R('0','xr',100);c.C('xr','ring',47e-6)
 c.R('tip','0',100000);c.R('ring','0',100000)
 c.R('tip','ring',load);c.C('tip','ring',500e-12)
 c.amplifier('in','fb','out',kind)
 if not g:c.tie('fb','out')
 return c.solve('in','out',ring='ring')
out={}; rows=[]
for cp,cc in itertools.product(CAPS,CABLE):
 z=mudhar(Ffull,cp*1e-9,cc*1e-12)
 m=metric(z,1.5,2)
 out[f'M|{cp}|{cc}']=[round(x,6) for x in m]
 for kind,rb,g,load in itertools.product(KINDS,RB,GAINS,LOADS):
  z=calc(kind,cp,cc,rb,g,load)
  values=metric(z,100,100)
  off=offset(kind,rb,g)
  # max sinusoidal input (open-circuit source equivalent) across band; conservative reserves at both rails.
  hv=[]
  for rail in RAILS:
   cm=max(0,rail-3-off); vo=max(0,rail-(3 if kind=='BJT' else 2)-off)
   lim=min(cm/np.max(np.abs(z[2])),vo/np.max(np.abs(z[3])))
   outpk=min(lim*np.max(abs(z[0])),vo)
   outdbu=20*np.log10(max(outpk,1e-12)/(np.sqrt(2)*.775))
   hv+=[round(float(lim),6),round(float(outdbu),5)]
   rows.append([kind,cp,cc,rb,g,load,rail,*values[:6],off,lim,outdbu])
  key=f'{kind}|{cp}|{cc}|{rb}|{g}|{load}'
  # [gain, delta20, delta20k, maxdev, EIN, outputnoise, DC stress, 6 headroom, 49 response points]
  out[key]=[round(float(x),6) for x in values[:6]]+[round(off,6)]+hv+[round(float(x),4) for x in values[8:]]
assert len(out)==len(CAPS)*len(CABLE)*(1+len(KINDS)*len(RB)*len(GAINS)*len(LOADS))
assert np.isfinite(np.array(rows,dtype=object)[:,1:].astype(float)).all()
with (D/'resultats.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['mode','Cp_nF','Cc_pF','Rin_Mohm','gain_dB','charge_ohm','rail_V','gain_reel_dB_1k','delta20_dB','delta20k_dB','maxdev_dB','EIN_uV_rms','noise_out_uV_rms','DC_stress_V','source_peak_max_V','out_envelope_dBu']);w.writerows(rows)
(D/'data.json').write_text(json.dumps({'cp':CAPS,'cc':CABLE,'rb':RB,'gain':GAINS,'rail':RAILS,'load':LOADS,'freq':Fplot.tolist(),'metrics':out},separators=(',',':'),allow_nan=False))
print('AC cases',len(out),'rail scenarios',len(rows))
for cp in [0.1,1,2.2,10,47,100]:
 for kind,rb in [('BJT',1),('FET',10),('DIRECT',10)]:
  a=out[f'{kind}|{cp}|100|{rb}|20|10000']
  print(cp,kind,'gain/20Hz/noise/offset/maxsource@15V',a[0],a[1],a[4],a[6],a[11], 'out estimate dBu',a[12])
