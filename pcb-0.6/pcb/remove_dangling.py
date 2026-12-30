import re
from pathlib import Path
D=Path(__file__).parent; f=D/'PIEZO-PRE-0.6-PRO.kicad_pcb'
report=(D/'DRC5.txt').read_text()
coords=set((round(float(x),4),round(float(y),4)) for x,y in re.findall(r'\[via_dangling\][^\n]*\n[^\n]*\n\s*@\(([0-9.]+) mm, ([0-9.]+) mm\): Via',report))
s=f.read_text(); count=[0]
def sub(m):
 if (round(float(m[1]),4),round(float(m[2]),4)) in coords:count[0]+=1;return ''
 return m[0]
s=re.sub(r'\n\t\(via\n\t\t\(at ([\d.]+) ([\d.]+)\)\n.*?\n\t\)',sub,s,flags=re.S)
print('removed',count[0],'of',len(coords)); assert count[0]==len(coords)
f.write_text(s)
