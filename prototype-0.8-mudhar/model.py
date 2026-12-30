#!/usr/bin/env python3
"""Comparative small-signal models. Linear AC + electronic/thermal noise only.
PRO uses the unchanged 0.6 nodal model. PURE and Mudhar newly modelled.
No nonlinear diode, leakage/DC drift, converter noise, phase margin, THD or mechanical sensor response.
"""
from pathlib import Path
import numpy as np, math, json, csv, itertools, time
from pro_reference import calc as pro,db
D=Path(__file__).parent
k=1.380649e-23; T=300
CAPS=[.1,.22,.47,1,2.2,4.7,10,15,22,47,100]
CABLE=[0,100,300,1000,2000]
GAIN=[0,10,20,30]
RB=[1,5.1,10,22,100]
CF=[.1,.22,.47,1,4.7,10,47]
RF=[47,220,470]
RS=[1000,4700]
F=np.geomspace(20,20000,193)
Fplot=F[::4]
Ffull=np.r_[F,1000.]
def vnoise_opa(f):
 return np.exp(np.interp(np.log(f),np.log([20,100,1000,10000,20000]),np.log([26e-9,11.8e-9,4.3e-9,2.9e-9,2.9e-9])))
def fit_white_corner(f,x30,x1k):
 k=(x30*x30-x1k*x1k)/(1/30-1/1000)
 return np.sqrt(np.maximum(x1k*x1k-k/1000+k/f,0))
class Circuit:
 def __init__(self,f,names):
  self.f=np.array(f);self.w=2j*np.pi*self.f;self.n={n:i for i,n in enumerate(names)}
  self.A=np.zeros((len(f),len(names),len(names)),complex);self.sig=np.zeros((len(f),len(names)),complex);self.noise=[]
 def adm(self,a,b,y):
  if a!='0':self.A[:,self.n[a],self.n[a]]+=y
  if b!='0':self.A[:,self.n[b],self.n[b]]+=y
  if a!='0' and b!='0':self.A[:,self.n[a],self.n[b]]-=y;self.A[:,self.n[b],self.n[a]]-=y
 def cur(self,a,b,v):
  c=np.zeros_like(self.sig)
  if a!='0':c[:,self.n[a]]+=v
  if b!='0':c[:,self.n[b]]-=v
  return c
 def R(self,a,b,r):
  self.adm(a,b,1/r);self.noise.append(self.cur(a,b,np.sqrt(4*k*T/r)))
 def C(self,a,b,c):self.adm(a,b,self.w*c)
 def tie(self,a,b):
  i=self.n[a];self.A[:,i,:]=0;self.A[:,i,i]=1;self.A[:,i,self.n[b]]=-1
  for x in self.noise:x[:,i]=0
  self.sig[:,i]=0
 def opa(self,p,m,o,kind):
  if kind=='OPA':
   A=1e6/(1+self.w/(2*np.pi*53));en=vnoise_opa(self.f);inn=6e-15
  else:
   A=1e5/(1+self.w/(2*np.pi*100));en=fit_white_corner(self.f,7e-9,4e-9);inn=fit_white_corner(self.f,2.5e-12,.6e-12)
  for n in [p,m]:
   if n!='0':self.noise.append(self.cur(n,'0',inn))
  i=self.n[o];self.A[:,i,:]=0;self.A[:,i,i]=1/A
  if p!='0':self.A[:,i,self.n[p]]-=1
  if m!='0':self.A[:,i,self.n[m]]+=1
  self.sig[:,i]=0
  for x in self.noise:x[:,i]=0
  v=np.zeros_like(self.sig);v[:,i]=en;self.noise.append(v)
 def solve(self,front,out,tip='tip',ring=None):
  Y=np.linalg.solve(self.A,np.stack([self.sig]+self.noise,axis=2))
  Z=Y[:,self.n[tip],:]-(Y[:,self.n[ring],:] if ring else 0)
  return Z[:,0],np.sqrt(np.sum(np.abs(Z[:,1:])**2,axis=1)),Y[:,self.n[front],0],Y[:,self.n[out],0]
def pure(f,cp,cc,rb,gain,rs,tvs_pF=.17,cin_pF=9):
 c=Circuit(f,['pz','in','fb','out','tip','ring'])
 c.C('pz','0',cp+cc+tvs_pF*1e-12);c.sig+=c.cur('pz','0',c.w*cp)
 c.R('pz','in',rs);c.R('in','0',rb);c.C('in','0',cin_pF*1e-12);c.C('in','fb',9.1e-12)
 if gain!=0:
  c.R('fb','0',1000);c.R('fb','out',{10:2150,20:9090,30:30100}[gain])
 c.R('out','tip',100);c.R('ring','0',100);c.R('tip','ring',10000);c.C('tip','ring',500e-12)
 c.opa('in','fb','out','OPA')
 if gain==0:c.tie('fb','out')
 return c.solve('in','out',ring='ring')
def mudhar(f,cp,cc):
 c=Circuit(f,['in','ref','fb','capfb','out','capout','tip'])
 # 2 x 56k at AC ground, C2=10uF, R1=1M; lossless sensor and capacitors.
 c.C('in','0',cp+cc+13e-12);c.sig+=c.cur('in','0',c.w*cp)
 c.R('in','ref',1e6);c.R('ref','0',28000);c.C('ref','0',10e-6)
 c.R('fb','capfb',1000);c.C('capfb','0',47e-6);c.R('out','fb',10000)
 c.R('out','capout',470);c.C('capout','tip',10e-6);c.R('tip','0',100000);c.R('tip','0',10000);c.C('tip','0',500e-12)
 c.opa('in','fb','out','NE')
 return c.solve('in','out')
def metric(z,cm,om):
 h,n,front,out=z;a=abs(h[-1]);rel=db(h[:-1]/h[-1])
 noise=np.sqrt(np.trapezoid(n[:-1]**2,F))*1e6
 lim=min(cm/np.max(np.abs(front)),om/np.max(np.abs(out)))
 return [float(db(a)),float(rel[0]),float(rel[-1]),float(np.max(np.abs(rel))),float(noise/a),float(noise),float(lim),float(np.angle(h[-1],deg=True)),*map(float,db(h[:-1][::4]))]
# Fields: gain, 20Hz rel, 20kHz rel, worst rel, EIN, out noise, input peak envelope, phase, curves.
def key(*parts):return '|'.join(str(x) for x in parts)
def run():
 t=time.time();table={};stats=[]
 def put(id,z,cm,om,meta):
  row=metric(z,cm,om);table[id]=[round(v,5 if i<8 else 3) for i,v in enumerate(row)]
  stats.append([id,*meta,*row[:8]])
 for cp,cab in itertools.product(CAPS,CABLE):
  p=cp*1e-9;cc=cab*1e-12
  put(key('M',cp,cab),mudhar(Ffull,p,cc),1.5,2.0,['Mudhar',cp,cab,20.83,1,'','',''])
  for g,rb in itertools.product(GAIN,RB):
   for rs in RS:
    put(key('P',cp,cab,g,rb,rs),pure(Ffull,p,cc,rb*1e6,g,rs),6,7,['PURE',cp,cab,g,rb,'','',rs])
   put(key('V',cp,cab,g,rb),pro(Ffull,mode='V',cp=p,cc=cc,rb=rb*1e6,gain=g,extra_pF=2,trs=True,load=10000),9,10,['PRO V',cp,cab,g,rb,'','',4700])
  for g,cf,rf in itertools.product(GAIN,CF,RF):
   put(key('Q',cp,cab,g,cf,rf),pro(Ffull,mode='Q',cp=p,cc=cc,cf=cf*1e-9,rfq=rf*1e6,gain=g,extra_pF=2,trs=True,load=10000),10,10,['PRO Q',cp,cab,g,'',cf,rf,220])
  print('done',cp,cab,'cases',len(table),flush=True)
 with open(D/'resultats.csv','w') as f:
  w=csv.writer(f);w.writerow(['key','architecture','Cp_nF','Cc_pF','gain_etage_dB','Rin_Mohm','Cf_nF','Rf_Mohm','Rserie_ohm','gain_reel_dB_1k','20Hz_rel_dB','20kHz_rel_dB','ecart_max_dB','EIN_1k_uV_RMS','bruit_sortie_uV_RMS','crête_source_max_V','phase_deg']);w.writerows(stats)
 obj={'frequencies':Fplot.tolist(),'caps':CAPS,'cables':CABLE,'gains':GAIN,'rb':RB,'cf':CF,'rf':RF,'rs':RS,'metrics':table}
 (D/'data.json').write_text(json.dumps(obj,separators=(',',':'),allow_nan=False))
 print('TOTAL',len(table),'seconds',time.time()-t)
 return obj
if __name__=='__main__':run()
