#!/usr/bin/python3
import pcbnew as p,json,xml.etree.ElementTree as ET
from pathlib import Path
D=Path(__file__).parent; name='PIEZO-PRE-0.6-PRO'
b=p.LoadBoard(str(D/(name+'.kicad_pcb')))
src=json.loads((D/'symbol_ids.json').read_text())
expected={(r[0],k):v for r in json.loads((D/'layout.json').read_text())['parts'] for k,v in r[-1].items() if v}
r=ET.parse(D/'schematic.xml').getroot()
sch={(n.get('ref'),n.get('pin')):net.get('name').lstrip('/') for net in r.findall('./nets/net') for n in net.findall('node') if not net.get('name').startswith('unconnected-')}
pcb={(f.GetReference(),a.GetNumber()):a.GetNetname().lstrip('/') for f in b.GetFootprints() for a in f.Pads() if a.GetNetCode()>0 and not a.GetNetname().startswith('unconnected-')}
assert expected==sch,(expected.keys()-sch.keys(),sch.keys()-expected.keys(),[(k,v,sch.get(k)) for k,v in expected.items() if sch.get(k)!=v])
assert expected==pcb,(expected.keys()-pcb.keys(),pcb.keys()-expected.keys())
for f in b.GetFootprints():
 path=p.KIID_PATH();path.push_back(p.KIID(src['root']));path.push_back(p.KIID(src['refs'][f.GetReference()]));f.SetPath(path)
 if f.GetReference().startswith("JP") or f.GetReference() in ("J103","J203"): f.SetAttributes(f.GetAttributes() & ~p.FP_EXCLUDE_FROM_BOM)
allnc={(node.get('ref'),node.get('pin')):net.get('name') for net in r.findall('./nets/net') if net.get('name').startswith('unconnected-') for node in net.findall('node')}
for f in b.GetFootprints():
 for pad in f.Pads():
  nc=allnc.get((f.GetReference(),pad.GetNumber()))
  if nc and pad.GetNetCode()==0:
   nn=p.NETINFO_ITEM(b,nc);b.Add(nn);pad.SetNet(nn)
for n in b.GetNetInfo().NetsByNetcode().values():
 if n.GetNetCode()>0 and not n.GetNetname().startswith('/') and not n.GetNetname().startswith('unconnected-'):n.SetNetname('/'+n.GetNetname())
stats={}
for ch in ('A','B'):
 for name2 in ('PZ','PLUS','MINUS','GUARD','GND'):
  n=ch+'_'+name2
  tracks=[t for t in b.GetTracks() if t.GetNetname().lstrip('/')==n]
  v=[t for t in tracks if isinstance(t,p.PCB_VIA)]
  segs=[t for t in tracks if not isinstance(t,p.PCB_VIA)]
  stats[n]={'vias':len(v),'total_track_mm':round(sum(p.ToMM(t.GetLength()) for t in segs),2)}
  if name2 in ('PZ','PLUS','MINUS'): assert not v
p.SaveBoard(str(D/(name+'.kicad_pcb')),b)
(D/'connectivity.json').write_text(json.dumps({'matched_signal_pins':len(expected),'net_count':len(set(expected.values())),'schematic_matches_pcb':True,'stats':stats},indent=2))
