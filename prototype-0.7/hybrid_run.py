import json,csv,itertools,numpy as np
from pathlib import Path
from model import pure,pro,Ffull,Fplot,metric,CAPS,CABLE,GAIN,RB
D=Path(__file__).parent
# 16pF nominal candidate PESD15VL1BA SOD323 and 10pF construction allowance.
# Headroom budget for nominal 9-V pair including isolation diode drop: +/-8.5V.
# Q uses 1k for bench protection (not pulse qualified), not 220R of prior board.
CF=[.1,.22,.47,1,2.2,4.7,10,47]; RF=[47,100,220,470];rows={};data=[]
def save(k,z,cm,om,r):
 a=metric(z,cm,om);rows[k]=[round(v,5 if i<8 else 3) for i,v in enumerate(a)]
 data.append([k,*r,*a[:8]])
for cp,cc in itertools.product(CAPS,CABLE):
 for g,rb in itertools.product(GAIN,RB):
  save(f'HV|{cp}|{cc}|{g}|{rb}',pure(Ffull,cp*1e-9,cc*1e-12,rb*1e6,g,4700,tvs_pF=16,cin_pF=17),5.5,6.5,['V',cp,cc,g,rb,'','',4700])
 for g,cf,rf in itertools.product(GAIN,CF,RF):
  save(f'HQ|{cp}|{cc}|{g}|{cf}|{rf}',pro(Ffull,mode='Q',cp=cp*1e-9,cc=cc*1e-12,cf=cf*1e-9,rfq=rf*1e6,gain=g,extra_pF=10,tvs_pF=16,riq=1000,trs=True,load=10000,relay_R=0),6.5,6.5,['Q',cp,cc,g,'',cf,rf,1000])
with open(D/'hybride-resultats.csv','w') as f:
 w=csv.writer(f);w.writerow(['key','mode','Cp_nF','Cc_pF','gain_etage_dB','Rin_Mohm','Cf_nF','Rf_Mohm','Rserie_ohm','gain_reel_dB_1k','20Hz_rel_dB','20kHz_rel_dB','ecart_max_dB','EIN_1k_uV_RMS','bruit_sortie_uV_RMS','crête_source_max_V','phase_deg']);w.writerows(data)
(D/'hybride-data.json').write_text(json.dumps({'frequencies':Fplot.tolist(),'caps':CAPS,'cables':CABLE,'gains':GAIN,'rb':RB,'cf':CF,'rf':RF,'metrics':rows},separators=(',',':'),allow_nan=False))
assert len(rows)==len(CAPS)*len(CABLE)*(len(GAIN)*len(RB)+len(GAIN)*len(CF)*len(RF))
assert all(len(a)==57 and np.isfinite(a).all() for a in rows.values())
print('HYBRID cases',len(rows))
for k in ['HV|10|100|20|10','HV|47|100|20|10','HQ|0.1|100|30|0.47|100','HQ|0.22|100|20|0.47|100','HQ|0.47|100|20|0.47|100','HQ|1|100|20|1|47','HQ|2.2|100|20|1|47','HQ|4.7|100|20|1|47']:
 print(k,rows[k][:8])
