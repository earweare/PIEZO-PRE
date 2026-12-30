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
# Each transfer computed once, assigned three rail envelope limits.
# rail headroom policy: 3V common mode, 2V out (conservative), 1V out aspirational.
# Include 2 pF additional parasitic capacitance as layout allowance; not extracted.
cases=[]
for cp,cc,g,trs,load in itertools.product([.1,.22,.47,1,2.2,4.7,10,22,47,100],[0,100,500,1000],[0,10,20,30],[False,True],[2000,10000]):
 for mode,var in [('V',[1,5.1,10,22,100]),('Q',[1,10,47])]:
  for v in var:
   a=dict(mode=mode,cp=cp*1e-9,cc=cc*1e-12,gain=g,trs=trs,load=load,extra_pF=2)
   a['rb' if mode=='V' else 'cf']=v*(1e6 if mode=='V' else 1e-9)
   h,n,front,out=calc(f,**a);h1,*_=calc([1000],**a)
   rr=db(h/h1[0]);nr=np.sqrt(integrate(n*n,f));g1=abs(h1[0])
   r=dict(mode=mode,Cp_nF=cp,Cc_pF=cc,load_type='TRS' if trs else 'TS',load_ohm=load,gain_dB=g,setting=v,gain_1k_db=round(float(db(h1[0])),4),delta20_dB=round(float(rr[0]),4),delta20k_dB=round(float(rr[-1]),4),max_abs_delta_dB=round(float(max(abs(rr))),4),noise_out_uVrms=round(float(nr*1e6),4),ein_uVrms=round(float(nr/g1*1e6),4))
   for rail in [9,12,15]:
    # output common-mode limit applies only at voltage front input, not charge summing node.
    lim=min((rail-3 if mode=='V' else rail-2)/max(abs(front)),(rail-2)/max(abs(out)))
    cases.append(dict(rail_V=rail,**r,max_input_peak_V=round(float(lim),6)))
write('sweep_rails.csv',cases)
# comparative reference: same sensor and load, +20dB and 10M.
ref=[r for r in cases if r['Cp_nF']==10 and r['Cc_pF']==100 and r['gain_dB']==20 and r['load_ohm']==10000 and r['load_type']=='TS' and r['mode']=='V' and r['setting']==10]
rails=[]
for rail,raw in [(9,12),(12,15),(15,18)]:
 for load,trs in itertools.product([2000,10000],[False,True]):
  rseries=100*(2 if trs else 1)
  for margin in [1,2]:
   peak=(rail-margin)*load/(load+rseries)
   rails.append(dict(rail_V=rail,raw_V=raw,load_ohm=load,load_type='TRS' if trs else 'TS',reserve_V=margin,output_peak_V=peak,output_dBu=float(db(peak/np.sqrt(2)/.775)),peak_output_current_mA=1000*peak/load))
write('headroom.csv',rails)
energy=[]
for (rail,raw),current,eff,cap in itertools.product([(9,12),(12,15),(15,18)],[21.5,25,35,50],[.65,.75,.85],[1200,2500]):
 # 4 OPA1655 x 3.9mA plus conservative 2 x 2.4mA LDO per raw rail.
 # Efficiencies illustrative; module max rail and low battery delivery not extrapolated.
 p=2*raw*current/1000/eff+.035
 energy.append(dict(rail_V=rail,raw_V=raw,raw_mA_per_rail=current,efficiency=eff,capacity_mAh=cap,usable_fraction=.8,input_W=p,input_A_at_3V3=p/3.3,autonomy_h=(cap/1000*3.7*.8)/p))
write('autonomy.csv',energy)
# LDO RC and noise: illustrative suppression, no claim of converter EMI/stability.
railnoise=[]
for rail,raw in [(9,12),(12,15),(15,18)]:
 for ceff,esr,psrr,f0,ripple in itertools.product([6,10,22],[.01,.05],[30,40,60],[20000,1250000],[10,50,100]):
  z=esr+2j*np.pi*f0*1e-9+1/(2j*np.pi*f0*ceff*1e-6)
  att=abs(z/(4.7+z))
  railnoise.append(dict(rail_V=rail,raw_V=raw,Ceff_uF=ceff,ESR_ohm=esr,frequency_Hz=f0,assumed_LDO_PSRR_dB=psrr,raw_mVpp=ripple,RC_dB=float(db(att)),rail_uVpp=ripple*1000*att*10**(-psrr/20),Ceff_meets_10uF=ceff>=10))
write('rail_ripple_scenarios.csv',railnoise)
# Parasitic sensitivity of the new reconfigurable front end; compare A0 model at 20MHz separately? system now 53MHz.
par=[]
for cp,cc,mode,v,extra in itertools.product([.1,.22,.47,1,10,100],[0,100,1000],['V','Q'],[1,10,100],[0,2,5,10]):
 if mode=='Q' and v==100:continue
 a=dict(mode=mode,cp=cp*1e-9,cc=cc*1e-12,gain=20,extra_pF=extra)
 a['rb' if mode=='V' else 'cf']=v*(1e6 if mode=='V' else 1e-9)
 x,n,_,_=calc(f,**a);h1,*_=calc([1000],**a)
 par.append(dict(Cp_nF=cp,Cc_pF=cc,mode=mode,setting=v,extra_pF=extra,gain_1k_db=float(db(h1[0])),max_abs_delta_dB=float(max(abs(db(x/h1[0])))),EIN_uVrms=float(np.sqrt(integrate(n*n,f))/abs(h1[0])*1e6)))
write('parasitics.csv',par)
# Explicit micro-piezo configurations (optional Rf/Cf not qualified and 1206 high-ohmic supply TBD).
tiny=[]
for cp,cc,cf,rfq,g in itertools.product([.1,.22,.47],[0,100,500,1000],[.1,.22],[220,470],[10,20,30]):
 a=dict(mode='Q',cp=cp*1e-9,cc=cc*1e-12,cf=cf*1e-9,rfq=rfq*1e6,gain=g,extra_pF=2)
 h,n,front,out=calc(f,**a);h1,*_=calc([1000],**a)
 tiny.append(dict(Cp_nF=cp,Cc_pF=cc,Cf_nF=cf,Rf_Mohm=rfq,gain_dB=g,peak_input_V_12V=float(min(10/max(abs(front)),10/max(abs(out)))),max_abs_delta_dB=float(max(abs(db(h/h1[0])))),EIN_uVrms=float(np.sqrt(integrate(n*n,f))/abs(h1[0])*1e6)))
write('tiny_experimental.csv',tiny)
# Capacitive coupling to victim (only passive V, no PCB extraction), and shared return scenario.
xt=[]
for cp,cc,cm,f0 in itertools.product([.1,1,10,100],[0,100,1000],[.001,.01,.1,1],[20,1000,20000]):
 y=1/100e6+2j*np.pi*f0*(cp*1e-9+cc*1e-12)
 c=2j*np.pi*f0*cm*1e-12
 xt.append(dict(Cp_nF=cp,Cc_pF=cc,Cmut_pF=cm,f_Hz=f0,coupling_dB=float(db(c/(y+c)))))
write('coupling.csv',xt)
# Ideal network ground scenario, not extracted return impedances.
gr=[]
for zg,g in itertools.product([.001,.01,.1],[0,10,20,30]):
 gr.append(dict(shared_Z_ohm=zg,victim_gain_dB=g,ratio_dB=float(db(1e-4*zg*10**(g/20)))))
write('shared_ground.csv',gr)
summary=dict(unique_transfer_cases=len(cases)//3,rail_cases=len(cases),by_rail=[dict(rail_V=r,flat=sum(c['rail_V']==r and c['max_abs_delta_dB']<=.2 for c in cases),flat_noise=sum(c['rail_V']==r and c['max_abs_delta_dB']<=.2 and c['ein_uVrms']<=2 for c in cases)) for r in [9,12,15]],reference=ref,rail_output=[x for x in rails if x['load_ohm']==10000 and x['load_type']=='TS'],autonomy=[x for x in energy if x['efficiency']==.75 and x['capacity_mAh']==2500 and x['raw_mA_per_rail'] in [21.5,25,35]],mini=[x for x in energy if x['efficiency']==.75 and x['capacity_mAh']==1200 and x['raw_mA_per_rail']==25])
(D/'summary.json').write_text(json.dumps(summary,indent=2))
print(json.dumps(summary,indent=2))
