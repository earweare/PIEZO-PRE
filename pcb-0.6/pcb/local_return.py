import pcbnew as p
from pathlib import Path
D=Path(__file__).parent
b=p.LoadBoard(str(D/'PIEZO-PRE-0.6-PRO.kicad_pcb'))
fs={f.GetReference():f for f in b.GetFootprints()}
def pp(r,n):return next(a for a in fs[r].Pads() if a.GetNumber()==str(n))
def add(a,c,net,w=.25):
 if a==c:return
 t=p.PCB_TRACK(b);t.SetStart(a);t.SetEnd(c);t.SetWidth(p.FromMM(w));t.SetLayer(p.F_Cu);t.SetNet(net);b.Add(t)
for n in (100,200):
 for i in (0,1):
  a=pp('C'+str(n+23+4*i),2)
  c=pp('R'+str(n+23+4*i),2)
  d=pp('C'+str(n+22+4*i),2)
  net=a.GetNet()
  # Connect the SET resistor and capacitor return directly to the local COUT ground pad.
  q=p.VECTOR2I(a.GetPosition().x,c.GetPosition().y)
  if i==1:add(a.GetPosition(),q,net);add(q,c.GetPosition(),net)
  q2=p.VECTOR2I(c.GetPosition().x,d.GetPosition().y)
  add(c.GetPosition(),q2,net);add(q2,d.GetPosition(),net)
p.SaveBoard(str(D/'PIEZO-PRE-0.6-PRO.kicad_pcb'),b)
