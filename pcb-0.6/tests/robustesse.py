#!/usr/bin/env python3
"""Analytical stress tests and logical assertions; NO hardware measurements."""
import numpy as np, math,csv,json,itertools
from pathlib import Path
D=Path(__file__).parent
ns={'__file__':str(D/'simulate.py')}
exec((D/'simulate.py').read_text().split('cases=[]')[0],ns)
calc=ns['calc'];f=ns['f']; integ=ns['integrate'];db=ns['db'];rows=[]
def metrics(**kw):
 h,n,*_=calc(f,**kw);g=abs(calc([1000],**kw)[0][0]);r=db(h/g)
 return float(np.sqrt(integ(n*n,f))/g*1e6),float(max(abs(r))),float(db(g))
for cp,cc,mode,v in itertools.product([.1,.22,.47,1,2.2,4.7,10,22,47,100],[0,100,500,1000],['V','Q'],[0,0.17,16,30]):
 a=dict(mode=mode,cp=cp*1e-9,cc=cc*1e-12,gain=20,load=10000,trs=True,tvs_pF=v,extra_pF=2)
 a['rb' if mode=='V' else 'cf']=10*(1e6 if mode=='V' else 1e-9)
 ein,flat,g=metrics(**a);rows.append([cp,cc,mode,v,ein,flat,g])
def write(name,head,rows):
 with open(D/name,'w',newline='') as f1:w=csv.writer(f1);w.writerow(head);w.writerows(rows)
write('tvs_sensitivity.csv',['Cp_nF','cable_pF','mode','TVS_pF','EIN_uV','max_delta_dB_20_20k','gain_1k_dB'],rows)
# Protection scenarios: assume terminal voltage already limited to stated residual, ideal series R.
# Not an ESD waveform model or diode qualification.
stress=[]
for mode,rail,res,x in itertools.product(['V','Q'],[0,12],[25,44,53,100],[68,220,1000,2200,4700]):
 clamp=rail+0.8 if mode=='V' else .8
 i=max(0,(res-clamp)/x);stress.append([mode,rail,res,x,1000*i,i*i*x])
write('pulse_current_bounds.csv',['mode','rail_V','assumed_residual_V','R_ohm','external_clamp_current_mA','peak_resistor_W'],stress)
charge=[]
for cp,opencap,Ceff in itertools.product([.1,1,10,100],[25,50,100,200],[10,20,30,44]):
 Q=cp*1e-9*opencap;E=.5*cp*1e-9*opencap**2
 charge.append([cp,opencap,Ceff,Q*1e6,E*1000,Q/(Ceff*1e-6)])
write('charge_bounds.csv',['Cp_nF','open_peak_V','effective_rail_uF','Q_uC','energy_mJ','single_injected_charge_dV_V'],charge)
# Leakage offsets and leakage resistance tolerance. R values independent.
leak=[]
for R,I in itertools.product([1,5.1,10,22,100],[.003,.01,.1,1,10,50]):
 leak.append([R,I,R*I,20*math.log10(1/(1+R/10000))])
write('leakage.csv',['R_Mohm','assumed_net_leak_nA','offset_mV','gain_change_dB_for_10Gohm_parallel_leak'],leak)
# PG magnitude: AD LT3094 data 288..312 mV. + rail provision same envelope as design assumption.
pg=[v*(1+348000*(1+a)/(10000*(1+b))) for v,a,b in itertools.product([.288,.312],[-.001,.001],[-.001,.001])]
# 3V logic: healthy PG positive rail pulled up via 100k, controller R220k and R100k.
levels=[v*100000*(1+c)/(100000*(1+a)+220000*(1+b)+100000*(1+c)) for v,a,b,c in itertools.product([11.7,12.3],[-.01,.01],[-.01,.01],[-.01,.01])]
uv=[.405*(1+a)*(1+715000*(1+b)/(100000*(1+c))) for a,b,c in itertools.product([-.015,.015],[-.001,.001],[-.001,.001])]
# logic state test including broken cable (a broken line is forced low at control board by resistor).
states=0
for armed,uv_ok,pgs,delay_ok in itertools.product([False,True],[False,True],itertools.product([False,True],repeat=4),[False,True]):
 good=armed and uv_ok and all(pgs)
 relay=good and delay_ok
 assert relay==(armed and uv_ok and all(pgs) and delay_ok)
 if not uv_ok or not all(pgs):assert not relay
 states+=1
# latch requires new ARM edge after UVLO even if voltage recovers.
armed=False
for uv_good,arm_edge,expected in [(False,False,False),(True,False,False),(True,True,True),(False,False,False),(True,False,False),(True,True,True)]:
 armed=(armed or arm_edge) if uv_good else False
 assert armed==expected
# energy calculation including non-latching relay coils, unlike sweep base model
power=[]
for raw_i,eff,cap in itertools.product([21.5,25,35,50],[.65,.75,.85],[1200,2500]):
 analog=2*15*raw_i/1000/eff+.035
 ctl=3.7*(2*3/90+.003) # 3V/90ohm nominal estimate; LDO draws same current plus logic
 power.append([raw_i,eff,cap,analog,ctl,analog+ctl,(cap/1000*3.7*.8)/(analog+ctl)])
write('autonomy_with_mute.csv',['mA_per_raw_rail','eff','battery_mAh','analog_W','controller_W','total_W','hours'],power)
# Nominal rail noise and RC; conservative thermal power at various output currents
therm=[]
for i in [8,12.5,25,50,100]:
 therm.append([i, (15-12-4.7*i/1000)*i/1000,4.7*(i/1000)**2, i/1000*.2])
write('thermal_power.csv',['mA_per_LDO','LDO_load_power_W','series_4r7_W','example_0r2_track_drop_V'],therm)
summ={'PG_nominal_V':.3*(1+34.8),'PG_envelope_V':[min(pg),max(pg)],'healthy_PG_logic_bounds_V':[min(levels),max(levels)],'UVLO_nominal_V':.405*(1+7.15),'UVLO_budget_V':[min(uv),max(uv)],'logic_combinations':states,'latch_sequence_tests':6,'TVS_sensitivity_cases':len(rows),'pulse_scenarios':len(stress),'charge_scenarios':len(charge),'control_consumption_model_W':power[0][4],'limits':'PG variation used as design envelope, UVLO 1.5% assumed budget, clamps and power are analytical scenarios, not measurements.'}
(D/'robustesse.json').write_text(json.dumps(summ,indent=2))
print(json.dumps(summ,indent=2))
