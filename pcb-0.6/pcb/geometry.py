import pcbnew as p,json
from pathlib import Path
D=Path(__file__).parent
b=p.LoadBoard(str(D/'PIEZO-PRE-0.6-PRO.kicad_pcb'))
def xy(v):return [round(p.ToMM(v.x)-100,3),round(p.ToMM(v.y)-100,3)]
parts=[]
for f in b.GetFootprints():
 r=f.GetReference()
 if r.startswith('H'):continue
 bb=f.GetBoundingBox(False,False)
 x,y=xy(bb.GetOrigin())
 w,h=p.ToMM(bb.GetWidth()),p.ToMM(bb.GetHeight())
 ht=8 if 'film' in f.GetValue() else (7 if r.startswith('J') and not r.startswith('JP') else (1.7 if r.startswith('U') else 1.4))
 parts.append([r,f.GetValue(),x,y,round(w,3),round(h,3),ht,f.IsDNP()])
tracks=[];vias=[];pads=[]
for t in b.GetTracks():
 if isinstance(t,p.PCB_VIA):vias.append(xy(t.GetPosition())+[round(p.ToMM(t.GetWidth(p.F_Cu)),3)])
 else:tracks.append([b.GetLayerName(t.GetLayer()),*xy(t.GetStart()),*xy(t.GetEnd()),round(p.ToMM(t.GetWidth()),3)])
for f in b.GetFootprints():
 for pad in f.Pads():
  bb=pad.GetBoundingBox();pads.append(xy(bb.GetOrigin())+[round(p.ToMM(bb.GetWidth()),3),round(p.ToMM(bb.GetHeight()),3)])
(D/'geometry.json').write_text(json.dumps({'parts':parts,'tracks':tracks,'vias':vias,'pads':pads},separators=(',',':')))
