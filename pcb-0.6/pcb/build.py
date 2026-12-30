#!/usr/bin/python3
# KiCad 10 Python API. Board study: 60 x 34 mm, 4 copper layers.
import pcbnew as p, numpy as np, heapq, math,json,csv,os
from pathlib import Path
D=Path(__file__).parent
b=p.BOARD(); b.SetCopperLayerCount(4)
O=(100,100); W,H=120,52
def pos(x,y):return p.VECTOR2I(p.FromMM(x+O[0]),p.FromMM(y+O[1]))
def xy(v):return (p.ToMM(v.x)-O[0],p.ToMM(v.y)-O[1])
nets={}; footprints={}; records=[]
def net(n):
 if n not in nets:
  a=p.NETINFO_ITEM(b,n); b.Add(a); nets[n]=a
 return nets[n]
def fp(ref,val,lib,name,x,y,ang,connections,desc=''):
 f=p.FootprintLoad('/usr/share/kicad/footprints/'+lib+'.pretty',name)
 if not f:raise Exception(name)
 f.SetFPID(p.LIB_ID(lib,name)); f.SetReference(ref);f.SetValue(val);f.SetPosition(pos(x,y));f.SetOrientationDegrees(ang)
 for a in f.Pads():
  n=connections.get(a.GetNumber())
  if n:a.SetNet(net(n))
 f.Reference().SetTextSize(p.VECTOR2I(p.FromMM(.8),p.FromMM(.8)))
 f.Reference().SetTextThickness(p.FromMM(.12));f.Value().SetVisible(False)
 if ref.startswith("H"):f.Reference().SetVisible(False)
 else:f.Reference().SetLayer(p.F_Fab)
 b.Add(f);footprints[ref]=f
 records.append((ref,val,lib+':'+name,x,y,ang,desc,connections))
 return f
def R(ref,v,x,y,a,n1,n2,desc=''):return fp(ref,v,'Resistor_SMD','R_1206_3216Metric',x,y,a,{'1':n1,'2':n2},desc)
def C(ref,v,x,y,a,n1,n2,desc='',size='1206_3216Metric'):return fp(ref,v,'Capacitor_SMD','C_'+size,x,y,a,{'1':n1,'2':n2},desc)
def U(ref,x,y,minus,plus,out):return fp(ref,'OPA1655DR','Package_SO','SOIC-8_3.9x4.9mm_P1.27mm',x,y,0,{'2':minus,'3':plus,'4':'-9V','6':out,'7':'+9V'},'TI single FET audio amplifier; NC 1,5,8')
def diode(ref,x,y,a,an,cat):return fp(ref,'BAS116,215','Package_TO_SOT_SMD','SOT-23',x,y,a,{'1':an,'3':cat},'Nexperia low-leakage clamp; NC 2')
def header(ref,v,x,y,a,ns):return fp(ref,v,'Connector_PinHeader_2.54mm',f'PinHeader_1x{len(ns):02d}_P2.54mm_Vertical',x,y,a,{str(i+1):n for i,n in enumerate(ns)},'Bench connector; keyed cable in final device')
def hole(ref,x,y):return fp(ref,'M2','MountingHole','MountingHole_2.2mm_M2',x,y,0,{})


# Revision P1: two analog paths + four independent LDOs, converter off-board.
# V/Q assembly selection: no live switch; one front amplifier per channel.
# 100/200 groups independent signal ground; one star via R119/R219.
for n,y0 in [(100,0),(200,26)]:
 ch='A' if n==100 else 'B'
 def N(s):return ch+'_'+s
 def ref(s,i):return s+str(n+i)
 def r(i,v,x,y,a,na,nb,d=''):
  return R(ref('R',i),v,x,y+y0,a,N(na),N(nb),d)
 def c(i,v,x,y,a,na,nb,d='',size='1206_3216Metric'):
  return C(ref('C',i),v,x,y+y0,a,N(na),N(nb),d,size)
 def u(i,x,y,minus,plus,out):
  return fp(ref('U',i),'OPA1655DR','Package_SO','SOIC-8_3.9x4.9mm_P1.27mm',x,y+y0,0,{'2':N(minus),'3':N(plus),'4':N('VN'),'6':N(out),'7':N('VP')},'Independent SOIC: no shared die')
 def d(i,x,y,a,an,cat):return diode(ref('D',i),x,y+y0,a,N(an),N(cat))
 header(ref('J',1),'PIEZO TS '+ch,3,10+y0,0,[N('PZ'),N('GND')])
 # Primary ESD diode is removable for comparative metrology; chassis pad returns directly to entry wall.
 fp(ref('D',5),'PESD15VY1BSF','Diode_SMD','Nexperia_DSN0603-2_0.6x0.3mm_P0.4mm',5.0,16.3+y0,0,{'1':N('PZ'),'2':N('CHASSIS')},'0.17pF primary TVS; close chassis bond; fit one TVS only')
 fp(ref('D',6),'PESD15VL1BA / DNP','Diode_SMD','D_SOD-323',3.4,19.5+y0,90,{'1':N('PZ'),'2':N('CHASSIS')},'Assembly alternative only; 16pF nominal, check leakage')
 fp(ref('J',3),'CHASSIS ENTRY','Connector_Wire','SolderWire-0.127sqmm_1x01_D0.48mm_OD1mm',3.0,23.1+y0,0,{'1':N('CHASSIS')},'Short wide strap to metal at jack; no connection to channel ground')
 footprints[ref('D',6)].SetDNP(True)
 r(1,'4.7k / V',11.5,12,0,'PZ','PLUS','V only; Q DNP')
 r(2,'220R / Q DNP',11.5,8,0,'PZ','MINUS','Q only; V DNP; pulse qualification required')
 r(3,'10M / 0R Q',8.6,14.8,0,'GND','PLUS','V 1/5.1/10/22/100 MΩ; Q fit 0Ω')
 r(4,'0R / 47M Q',19,2.2,0,'MINUS','BUF','V 0Ω; Q 47M or experimental 220/470M')
 c(1,'10n C0G / Q DNP',19,5.1,0,'MINUS','BUF','Q 1/10/47nF; V DNP; 1206 C0G')
 u(1,20.5,10.2,'MINUS','PLUS','BUF')
 d(1,12.8,18.0,0,'PLUS','VP')
 d(2,17.8,18.0,180,'VN','PLUS')
 d(3,7.5,3.8,0,'MINUS','GND')
 d(4,12.5,3.8,180,'GND','MINUS')
 # Q clamp diodes MUST be DNP in voltage mode (negative input follows output).
 # V clamp diodes DNP in Q. R5/R6 select driven or grounded guard.
 r(5,'100R / V',25.5,17.8,0,'BUF','GUARD','V populated; Q DNP')
 r(6,'0R / Q DNP',30.4,18.3,0,'GUARD','GND','Q populated; V DNP')
 c(2,'100n 50V',26,7.5,90,'VP','GND','X7R local bypass','0805_2012Metric')
 c(3,'100n 50V',21.5,14.7,0,'VN','GND','X7R local bypass','0805_2012Metric')
 fp(ref('C',4),'470n film 63V','Capacitor_THT','C_Rect_L7.2mm_W3.5mm_P5.00mm',28.0,12.0+y0,0,{'1':N('BUF'),'2':N('GIN')},'WIMA MKS2 470n 63V; retain film')
 r(7,'330k',35.0,17.0,90,'GIN','GND')
 u(2,42.0,10.2,'FB','GIN','GOUT')
 r(8,'1k 0.1%',35.5,7.2,0,'GND','FB')
 r(9,'30.1k 0.1%',40.0,2.4,0,'FB','GOUT','Permanent feedback; gain +29.86 dB')
 r(10,'2.32k 0.1%',45.0,2.4,0,'GOUT','G10')
 r(11,'13k 0.1%',50.0,2.4,0,'GOUT','G20')
 for i,x,bb in [(1,40.5,'GOUT'),(2,45.5,'G10'),(3,50.5,'G20')]:
  fp(ref('JP',i),'OPEN / '+str([0,10,20][i-1])+'dB','Jumper','SolderJumper-2_P1.3mm_Open_Pad1.0x1.5mm',x,5.6+y0,0,{'1':N('FB'),'2':N(bb)},'Bridge exactly one, power OFF; none=30dB')
 c(5,'100n 50V',46.8,16.3,0,'VP','GND','X7R local bypass','0805_2012Metric')
 c(6,'100n 50V',41.3,15.2,0,'VN','GND','X7R local bypass','0805_2012Metric')
 r(12,'100R 0.1%',49.0,10.3,0,'GOUT','TIP','Matched thin film')
 r(13,'100R 0.1%',49.0,13.3,0,'GND','RING','Passive cold leg, impedance balanced')
 header(ref('J',2),'TRS OUT '+ch,55,10+y0,0,[N('TIP'),N('RING'),N('GND')])
 c(7,'4.7u 50V',52.8,18.0,0,'VP','GND','Local bulk, onboard LDO output caps supplement','1206_3216Metric')
 c(8,'4.7u 50V',47.0,19.5,0,'VN','GND','Local bulk','1206_3216Metric')
 # Power tiles. 12V nominal active build; 9V / 15V variants via RSET.
 for i,s,x,raw,out in [(0,'P',72,'RAW_P','VP'),(1,'N',96,'RAW_N','VN')]:
  inn=N('VIN'+s); sett=N('SET'+s); il=N('ILIM'+s); out=N(out)
  R(ref('R',21+i*4),'4.7R 0.25W',x-8.8,13.8+y0,0,raw,inn,'Branch RC, verify effective capacitance and damping')
  C(ref('C',21+i*4),'22u 50V',x-6.0,7.6+y0,180,inn,N('GND'),'>=10uF effective at raw voltage','1210_3225Metric')
  pg=N('PG'+s); pgfb=N('PGFB'+s)
  pins={'1':inn,'2':inn,'3':inn,'4':inn if i==0 else pg,'5':pg if i==0 else pgfb,'6':il,'7':pgfb if i==0 else None,'8':sett,'9':N('GND'),'10':out,'11':out,'12':out,'13':N('GND') if i==0 else inn}
  fp(ref('U',3+i),'LT3045EMSE#PBF' if i==0 else 'LT3094EMSE#PBF','Package_SO','MSOP-12-1EP_3x4.039mm_P0.65mm_EP1.651x2.845mm',x,9+y0,0,pins,'EP positive GND, negative VIN; no switching circuitry')
  R(ref('R',22+i*4),'1.50k' if i==0 else '37.4k',x-3.5,16.3+y0,0,il,N('GND'),'Nominal 100mA programmable limit')
  R(ref('R',23+i*4),'120k 0.1%',x+6.3,12.7+y0,0,sett,N('GND'),'12V nominal. 90.0k for 9V. 150k theoretical 15V: maximum setting; tolerance/headroom review')
  C(ref('C',22+i*4),'22u 50V SET',x+6.3,16.0+y0,0,sett,N('GND'),'Effective >=4.7uF at actual SET voltage','1210_3225Metric')
  C(ref('C',23+i*4),'22u 50V',x+6.0,6.0+y0,0,out,N('GND'),'Output pair effective >=10uF total','1210_3225Metric')
  C(ref('C',24+i*4),'22u 50V',x+6.0,2.1+y0,0,out,N('GND'),'DC bias and ESR/ESL verification mandatory','1210_3225Metric')
  # Independent rail good; thresholds ~10.74V typical; local pull-up to positive regulated rail.
  R(ref('R',31+i*4),'348k 0.1%',x-6.0,19.8+y0,0,out,pgfb,'PGFB divider upper, ~10.74V magnitude (verify tolerance)')
  R(ref('R',32+i*4),'10k 0.1%',x-.6,22.0+y0,0,pgfb,N('GND'),'PGFB divider lower')
  R(ref('R',33+i*4),'100k',x+6.8,20.5+y0,0,N('VP'),pg,'PG pull-up to VP; controller 220k/100k divider, broken lead low')
  R(ref('R',34+i*4),'47k',x+11.3,10.5+y0,90,out,N('GND'),'Rail bleed ~0.255mA')
  fp(ref('D',7+i),'BZT52H-C15','Diode_SMD','D_SOD-123F',x+11.1,5.3+y0,90,{'1':out if i==0 else N('GND'),'2':N('GND') if i==0 else out},'15V shunt; cathode pin1; pulse/thermal characterization obligatory')
 # short, separate branch return to star (0Ω link/measure current isolation)
 R(ref('R',19),'0R LINK',116,18.0+y0,90,N('GND'),'STAR','Single star return per channel; do not bond ground elsewhere')
 # set DNP default voltage mode, +20dB selected JP3 by assembly.
 for i in [2]:footprints[ref('R',i)].SetDNP(True)
 for i in [3,4]:footprints[ref('D',i)].SetDNP(True)
 footprints[ref('C',1)].SetDNP(True); footprints[ref('R',6)].SetDNP(True)
header('J1','RAW ±15V / STAR',108,25.0,90,['RAW_P','STAR','RAW_N'])
for ch,y0,n in [('A',0,100),('B',26,200)]:
 header('J'+str(n+4),'PG+ / PG-',115,10+y0,0,[ch+'_PGP',ch+'_PGN'])
for i,(x,y) in enumerate([(3,3),(8,49),(117,3),(117,49)],1):hole('H'+str(i),x,y)
# edge, silk labels
def line(x1,y1,x2,y2,layer=p.Edge_Cuts,w=.05):
 a=p.PCB_SHAPE(b);a.SetShape(p.SHAPE_T_SEGMENT);a.SetStart(pos(x1,y1));a.SetEnd(pos(x2,y2));a.SetLayer(layer);a.SetWidth(p.FromMM(w));b.Add(a)
for a,c in zip([(0,0),(W,0),(W,H),(0,H)],[(W,0),(W,H),(0,H),(0,0)]):line(*a,*c)
def label(t,x,y,size=.85):
 a=p.PCB_TEXT(b);a.SetText(t);a.SetPosition(pos(x,y));a.SetTextSize(p.VECTOR2I(p.FromMM(size),p.FromMM(size)));a.SetTextThickness(p.FromMM(.12));a.SetLayer(p.F_SilkS);b.Add(a)
label('PIEZO PRE 0.6 PRO / P2',27,25.0,.85)
label('A',3,6.5,.85)
label('B',3,32.5,.85)
# grid router. Only top layer for HIZ and QSUM. Top/back + In2 general. In1 is GND plane.
step=.10; nx=int(W/step)+1; ny=int(H/step)+1
layers=[p.F_Cu,p.B_Cu,p.In2_Cu]; L=len(layers)
# obstacle cells occupied by physical shapes, per net; pad rectangle conservative.
occ=np.zeros((L,ny,nx),dtype=np.int16)
nid={n:i+1 for i,n in enumerate(nets)}; PADCLR=.20; TW=.15
def grid(x,y):return (round(x/step),round(y/step))
def paint(l,xmin,ymin,xmax,ymax,n):
 x0=max(0,math.ceil(xmin/step));x1=min(nx-1,math.floor(xmax/step))
 y0=max(0,math.ceil(ymin/step));y1=min(ny-1,math.floor(ymax/step))
 if x1>=x0 and y1>=y0:
  q=occ[l,y0:y1+1,x0:x1+1]; q[(q==0)|(q==n)]=n
pads={n:[] for n in nets}
for f in footprints.values():
 for pp in f.Pads():
  x,y=xy(pp.GetPosition()); box=pp.GetBoundingBox()
  x0,y0=xy(box.GetOrigin()); x1=x0+p.ToMM(box.GetWidth()); y1=y0+p.ToMM(box.GetHeight())
  n=pp.GetNetname(); code=nid.get(n,-1)
  lay=[i for i,l in enumerate(layers) if pp.IsOnLayer(l)]
  if not lay:lay=list(range(L))
  for l in lay:paint(l,x0-PADCLR-TW/2,y0-PADCLR-TW/2,x1+PADCLR+TW/2,y1+PADCLR+TW/2,code)
  if n:pads[n].append((x,y,lay,f.GetReference()+'.'+pp.GetNumber()))
# Keep other-layer signal traces off the high impedance region.
for y0 in (0,26):
 for l in (1,2):paint(l,5.5,1.3+y0,18.8,19.5+y0,-1)
# routing helper; via footprints are through-hole.
def track(n,l,a,c):
 if math.dist(a,c)<.00001:return
 t=p.PCB_TRACK(b);t.SetStart(pos(*a));t.SetEnd(pos(*c));t.SetLayer(layers[l]);t.SetWidth(p.FromMM(TW));t.SetNet(nets[n]);b.Add(t)
via_points=[]
def via(n,x,y):
 if any(math.dist((x,y),(xx,yy))<.001 and nn==n for xx,yy,nn in via_points):return
 via_points.append((x,y,n))
 v=p.PCB_VIA(b);v.SetPosition(pos(x,y));v.SetWidth(p.FromMM(.60));v.SetDrill(p.FromMM(.30));v.SetViaType(p.VIATYPE_THROUGH);v.SetLayerPair(p.F_Cu,p.B_Cu);v.SetNet(nets[n]);b.Add(v)
 for l in range(L):paint(l,x-.60,y-.60,x+.60,y+.60,nid[n])
def route(n,src,target,allowed):
 sx,sy,sl,sr=src;tx,ty,tl,tr=target; sxg,syg=grid(sx,sy);txg,tyg=grid(tx,ty)
 code=nid[n]
 starts=[(l,sxg,syg) for l in sl if l in allowed]
 goals={(l,txg,tyg) for l in tl if l in allowed}
 if not starts or not goals:return False
 def free(l,x,y):
  # Channel traces stay within their respective halves. STAR/RAW only power-side x>=57mm.
  if n.startswith('A_') and y*step>25.6:return False
  if n.startswith('B_') and y*step<26.0:return False
  if n in ('STAR','RAW_P','RAW_N') and x*step<56:return False
  return 6<=x<nx-6 and 6<=y<ny-6 and occ[l,y,x] in (0,code)
 def h(l,x,y):return max(abs(x-txg),abs(y-tyg))+.4142*min(abs(x-txg),abs(y-tyg))+(0 if l in tl else 4)
 costs={s:0 for s in starts}; parents={}; heap=[(h(*s),0,s) for s in starts];heapq.heapify(heap)
 goal=None
 moves=[(1,0,1),(-1,0,1),(0,1,1),(0,-1,1),(1,1,1.414),(-1,1,1.414),(1,-1,1.414),(-1,-1,1.414)]
 while heap and len(costs)<110000:
  _,g,s=heapq.heappop(heap)
  if g!=costs.get(s):continue
  if s in goals:goal=s;break
  l,x,y=s
  for dx,dy,cost in moves:
   xx=x+dx;yy=y+dy
   if not free(l,xx,yy):continue
   if dx and dy and (not free(l,x+dx,y) or not free(l,x,y+dy)):continue
   t=(l,xx,yy); ng=g+cost+(0 if l==0 else .015)
   if ng<costs.get(t,1e99):costs[t]=ng;parents[t]=s;heapq.heappush(heap,(ng+h(*t),ng,t))
  if len(allowed)>1 and 5<=x<nx-5 and 5<=y<ny-5:
   # via 0.6mm + clearance: inspect radius about grid position
   a=occ[:,y-6:y+7,x-6:x+7]
   if np.all((a==0)|(a==code)) and all(math.dist((x*step,y*step),(vx,vy))>=.65 or (math.dist((x*step,y*step),(vx,vy))<.001 and vn==n) for vx,vy,vn in via_points):
    for l2 in allowed:
     if l2==l:continue
     t=(l2,x,y);ng=g+14
     if ng<costs.get(t,1e99):costs[t]=ng;parents[t]=s;heapq.heappush(heap,(ng+h(*t),ng,t))
 if goal is None:return False
 path=[goal]
 while path[-1] in parents:path.append(parents[path[-1]])
 path.reverse();track(n,path[0][0],(sx,sy),(path[0][1]*step,path[0][2]*step))
 # merge collinear segments
 prev=path[0]; start=prev; old=None
 for q in path[1:]:
  if q[0]!=prev[0]:
   track(n,start[0],(start[1]*step,start[2]*step),(prev[1]*step,prev[2]*step))
   via(n,q[1]*step,q[2]*step);start=q;old=None
  else:
   direc=(q[1]-prev[1],q[2]-prev[2])
   if old is not None and direc!=old:
    track(n,start[0],(start[1]*step,start[2]*step),(prev[1]*step,prev[2]*step));start=prev
   old=direc
  prev=q
 track(n,start[0],(start[1]*step,start[2]*step),(prev[1]*step,prev[2]*step))
 track(n,goal[0],(txg*step,tyg*step),(tx,ty))
 for l,x,y in path:paint(l,x*step-.36,y*step-.36,x*step+.36,y*step+.36,code)
 return True

# Local regulator decoupling and force/sense geometry. Route critical copper first.
def fixed(n,a,c,w=.15):
 t=p.PCB_TRACK(b);t.SetStart(pos(*a));t.SetEnd(pos(*c));t.SetLayer(p.F_Cu);t.SetWidth(p.FromMM(w));t.SetNet(nets[n]);b.Add(t)
 for xx,yy in np.linspace(a,c,max(2,int(math.dist(a,c)/.07))):paint(0,xx-.27,yy-.27,xx+.27,yy+.27,nid[n])
def chain(n,pts,w=.15):
 for a,c in zip(pts,pts[1:]):fixed(n,a,c,w)
def padpos(f,num):
 pp=next(q for q in footprints[f].Pads() if q.GetNumber()==str(num));return xy(pp.GetPosition())
def forget(n,refs):
 pads[n]=[a for a in pads[n] if a[3] not in refs]
for ch,y0,n0 in [('A',0,100),('B',26,200)]:
 for i,x in [(0,72),(1,96)]:
  ref='U'+str(n0+3+i);s='P' if i==0 else 'N';y=9+y0
  inn=ch+'_VIN'+s;out=ch+'_V'+s;gnd=ch+'_GND';sett=ch+'_SET'+s
  ci='C'+str(n0+21+i*4);co='C'+str(n0+23+i*4)
  cin=padpos(ci,1);cout=padpos(co,1)
  # IN pins and EN (direct) joined at left of package. Wide after fanout.
  ipins=[1,2,3,4] if i==0 else [1,2,3]
  for k in ipins:fixed(inn,padpos(ref,k),(x-3.25,padpos(ref,k)[1]))
  chain(inn,[(x-3.25,padpos(ref,ipins[0])[1]),(x-3.25,padpos(ref,ipins[-1])[1])],.32)
  chain(inn,[(x-3.25,padpos(ref,1)[1]),(x-3.65,cin[1]),cin],.32)
  forget(inn,[ref+'.'+str(k) for k in ipins])
  # OUT12/11 force path. OUTS10 separate copper joins at COUT pad only.
  for k in [11,12]:fixed(out,padpos(ref,k),(x+3.1,padpos(ref,k)[1]))
  chain(out,[(x+3.1,padpos(ref,11)[1]),(x+3.1,padpos(ref,12)[1]),(x+3.55,cout[1]),cout],.26)
  chain(out,[padpos(ref,10),(x+4.5,padpos(ref,10)[1]),(x+4.5,cout[1]),cout],.15)
  forget(out,[ref+'.10',ref+'.11',ref+'.12'])
  # EP connection: positive GND pin, negative IN/EN pin. Dedicated via outside EP.
  ep=gnd if i==0 else inn
  target=padpos(ref,9 if i==0 else 3)
  chain(ep,[(x,y),(x,y+(target[1]-y)),target],.25)
  chain(ep,[(x,y),(x,y+2.7)],.30);via(ep,x,y+2.7)
  forget(ep,[ref+'.13'])
  pads[ep].append((x,y+2.7,[1,2],ref+'.EPescape'))
  # GND pin via short exit; SET routed as a separate net; other signal fanouts via.
  for pp in footprints[ref].Pads():
   if not pp.GetNumber():continue
   num=int(pp.GetNumber());nn=pp.GetNetname()
   if num in [13,10,11,12]+ipins or not nn:continue
   px,py=xy(pp.GetPosition());sign=-1 if num<=6 else 1
   ex=round(x+sign*(3.2 if i==1 and num==4 else (3.7 if num%2 else 4.7)),1);ey=round(py,1)
   chain(nn,[(px,py),(ex,py),(ex,ey)]);via(nn,ex,ey)
   forget(nn,[ref+'.'+str(num)]);pads[nn].append((ex,ey,[1,2],ref+'.'+str(num)+'escape'))
# Tiny TVS: escape each pad outward before grid router. No route through the interdigital gap.
for ch,n0,y0 in [('A',100,0),('B',200,26)]:
 ref='D'+str(n0+5)
 for k,nn,ex in [(1,ch+'_PZ',3.8),(2,ch+'_CHASSIS',6.2)]:
  px,py=padpos(ref,k)
  fixed(nn,(px,py),(ex,py))
  forget(nn,[ref+'.'+str(k)])
  pads[nn].append((ex,py,[0],ref+'.'+str(k)+'escape'))
# fixed exit for narrow solder jumpers: fan out away from pad spacing.
for ref,ff in footprints.items():
 if not ref.startswith('JP'):continue
 cx,cy=xy(ff.GetPosition())
 for pp in ff.Pads():
  num=int(pp.GetNumber()); n=pp.GetNetname(); px,py=xy(pp.GetPosition())
  ex=round(cx+(-2.0 if num==1 else 2.0),1);ey=round(py,1)
  track(n,0,(px,py),(ex,py));via(n,ex,ey)
  for xx in np.linspace(px,ex,30):paint(0,xx-.36,py-.36,xx+.36,py+.36,nid[n])
  pads[n]=[a for a in pads[n] if a[3]!=ref+'.'+str(num)]+[(ex,ey,[1,2],ref+'.'+str(num)+'escape')]
order=[]
for k in ['PLUS','MINUS','FB','GUARD','BUF','PZ','CHASSIS','GIN','GOUT','G10','G20','TIP','RING','SETP','SETN','PGFBP','PGFBN','PGP','PGN','ILIMP','ILIMN','VINP','VINN','VP','VN','GND']:
 for ch in ['A','B']:order.append(ch+'_'+k)
order+=['RAW_P','RAW_N','STAR']
fails=[]
for n in order:
 ps=pads[n]
 if len(ps)<2:continue
 remaining=ps[1:]; attached=[ps[0]]
 while remaining:
  pairs=sorted((math.dist(a[:2],c[:2]),i,j) for i,a in enumerate(attached) for j,c in enumerate(remaining))
  ok=False
  for dist,i,j in pairs:
   if route(n,attached[i],remaining[j],[0] if n.endswith(('_PLUS','_MINUS','_PZ','_CHASSIS')) else list(range(L))):
    attached.append(remaining.pop(j));ok=True;break
  if not ok:
   fails.extend((n,a[3]) for a in remaining);break
 print(n,'connected',len(attached),'/',len(ps),flush=True)
def zone(n,l,poly,holes=[]):
 z=p.ZONE(b);z.SetLayer(l);z.SetNet(nets[n]);z.SetLocalClearance(p.FromMM(.25));z.SetPadConnection(p.ZONE_CONNECTION_FULL);z.SetMinThickness(p.FromMM(.2));o=z.Outline();o.NewOutline()
 for x,y in poly:o.Append(int(pos(x,y).x),int(pos(x,y).y))
 for hole in holes:
  oi=o.NewHole()
  for x,y in hole:o.Append(int(pos(x,y).x),int(pos(x,y).y),0,oi)
 b.Add(z)
 return z


for ch,y0,y1,y2 in [('A',0,.6,25.2),('B',26,26.2,51.4)]:
 zone(ch+'_GND',p.In1_Cu,[(.6,y1),(119.4,y1),(119.4,y2),(.6,y2)], [[(5.5,1.3+y0),(18.8,1.3+y0),(18.8,19.5+y0),(5.5,19.5+y0)]])
 # Guard island on F.Cu, not a shield claim; MUST fit R5(V) or R6(Q).
 zone(ch+'_GUARD',p.F_Cu,[(5.6,1.2+y0),(23.9,1.2+y0),(23.9,16.1+y0),(31.4,16.1+y0),(31.4,20.4+y0),(5.6,20.4+y0)])
p.SaveBoard(str(D/'PIEZO-PRE-0.6-PRO.kicad_pcb'),b)
(D/'layout.json').write_text(json.dumps({'size_mm':[W,H],'parts':records,'router_unconnected':fails},indent=2))
with (D/'BOM.csv').open('w') as f:
 w=csv.writer(f,delimiter=';');w.writerow(['Ref','Valeur','Empreinte','X mm','Y mm','Rotation','Notes'])
 for r in records:w.writerow(r[:-1])
print('ROUTER FAILS:',fails)
