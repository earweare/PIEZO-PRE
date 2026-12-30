#!/usr/bin/env python3
"""Small-signal nodal analysis, not a manufacturer macromodel or test hardware.
OPA1655 finite A(f) with A0=1e6, 53 MHz single-pole gain-bandwidth; typical
en interpolated from TI curves/table and in constant 6 fA/√Hz.
Diode nonlinear behavior, slew, clipping recovery, phase margin, DC/DC and
real piezo loss are NOT modeled. Capacitors lossless. Temperature 300 K.
"""
import numpy as np, json,csv,math,itertools
from pathlib import Path
D=Path(__file__).parent
k=1.380649e-23; T=300
f=np.geomspace(20,20000,301)
def integrate(y, x):return np.trapezoid(y,x)
def calc(freq,mode='V',cp=10e-9,cc=100e-12,rb=10e6,cf=10e-9,gain=20,load=10000,trs=False,riq=220,rfq=47e6,extra_pF=0,rin_v=4700,tvs_pF=.17,relay_R=.1):
 freq=np.atleast_1d(freq); w=2j*np.pi*freq; F=len(freq)
 names=['pz','in','fb1','buf','gin','fb2','out','tip','ring']; ix={x:i for i,x in enumerate(names)}; N=len(names)
 A=np.zeros((F,N,N),complex); sig=np.zeros((F,N),complex); ns=[]
 def shunt(a,b,y):
  if a!='0': A[:,ix[a],ix[a]]+=y
  if b!='0': A[:,ix[b],ix[b]]+=y
  if a!='0' and b!='0': A[:,ix[a],ix[b]]-=y;A[:,ix[b],ix[a]]-=y
 def cur(a,b,amp):
  v=np.zeros((F,N),complex)
  if a!='0':v[:,ix[a]]+=amp
  if b!='0':v[:,ix[b]]-=amp
  return v
 def resistor(a,b,r):
  shunt(a,b,1/r);ns.append(cur(a,b,np.sqrt(4*k*T/r)))
 def cap(a,b,c):shunt(a,b,w*c)
 # voltage source through Cp, cable shunt
 cap('pz','0',cp+cc+tvs_pF*1e-12);sig+=cur('pz','0',w*cp)
 resistor('pz','in',rin_v if mode=='V' else riq)
 # opamp output rows replace KCL; evaluate A(f) and e_n. Feedback differential cap
 opA=1e6/(1+w/(2*np.pi*53))
 en=np.exp(np.interp(np.log(freq),np.log([20,100,1000,10000,20000]),np.log([26e-9,11.8e-9,4.3e-9,2.9e-9,2.9e-9])))
 def op(plus,minus,out):
  # input current noise into each actual input
  if plus!='0':ns.append(cur(plus,'0',6e-15))
  if minus!='0':ns.append(cur(minus,'0',6e-15))
  row=ix[out]; A[:,row,:]=0; A[:,row,row]=1/opA
  if plus!='0':A[:,row,ix[plus]]-=1
  if minus!='0':A[:,row,ix[minus]]+=1
  # discard currents into ideal controlled voltage output
  for v in ns:v[:,row]=0
  sig[:,row]=0
  v=np.zeros((F,N),complex);v[:,row]=en;ns.append(v)
 if mode=='V':
  resistor('in','0',rb);cap('in','0',(7+extra_pF)*1e-12) # 4pF clamps + 1.9 pF common + margin
  # fb1 short to buf by exact constraint; differential capacitance to buf.
  cap('in','buf',9.1e-12)
  A[:,ix['fb1'],ix['fb1']]=1;A[:,ix['fb1'],ix['buf']]=-1
  op('in','fb1','buf')
 else:
  cap('in','0',(15+extra_pF)*1e-12);resistor('in','buf',rfq);cap('in','buf',cf)
  A[:,ix['fb1'],ix['fb1']]=1
  op('0','in','buf')
 cap('buf','gin',470e-9);resistor('gin','0',330e3)
 cap('gin','0',1.9e-12);cap('gin','fb2',9.1e-12)
 resistor('fb2','0',1000)
 rr={0:0,10:2320,20:13000,30:None}[gain]
 if rr==0:
  # Zero dB exact feedback short; replace FB2 equation, ignore noise in 1k load.
  A[:,ix['fb2'],:]=0;A[:,ix['fb2'],ix['fb2']]=1;A[:,ix['fb2'],ix['out']]=-1
  for v in ns:v[:,ix['fb2']]=0
 else:
  resistor('out','fb2',30100)
  if rr:resistor('out','fb2',rr)
 resistor('out','tip',100+relay_R)
 resistor('ring','0',100+relay_R)
 if trs:resistor('tip','ring',load);cap('tip','ring',500e-12)
 else:resistor('tip','0',load);cap('tip','0',500e-12)
 op('gin','fb2','out')
 # voltage noise of opamp emerges from equation; no output impedance or phase margin model
 # solve simultaneously signal + independent thermal and electronic sources
 B=np.stack([sig]+ns,axis=2)
 X=np.linalg.solve(A,B)
 Y=X[:,ix['tip'],:]-(X[:,ix['ring'],:] if trs else 0)
 return Y[:,0],np.sqrt(np.sum(np.abs(Y[:,1:])**2,axis=1)),X[:,ix['buf'],0],X[:,ix['out'],0]
def db(x):return 20*np.log10(np.maximum(abs(x),1e-30))
def scalar(args):
 h,n,front,out=calc(f,**args); h1,n1,fr1,ou1=calc([1000],**args)
 nr=np.sqrt(integrate(n*n,f));g=abs(h1[0]);ein=nr/g
 return {'gain_1k_db':float(db(h1[0])),'20Hz_rel_db':float(db(h[0]/h1[0])),'20kHz_rel_db':float(db(h[-1]/h1[0])),'noise_out_uVrms':float(nr*1e6),'ein_1k_referred_uVrms':float(ein*1e6),'input_limit_peak_V_6Vcm_7Vout':float(min((6 if args.get('mode','V')=='V' else 7)/max(abs(fr1[0]),1e-12),7/max(abs(ou1[0]),1e-12))),'phase_1k_deg':float(np.angle(h1[0],deg=True))}
def write(name,data):
 with (D/name).open('w') as stream:
  w=csv.DictWriter(stream,fieldnames=data[0].keys());w.writeheader();w.writerows(data)
