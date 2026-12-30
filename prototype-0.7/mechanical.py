from pathlib import Path
import json,itertools
# x y z, width depth height, mm; internal coordinates, reserved envelopes, not real part STEP.
parts={
 'in_a':(0,5,12,35,20,20),'in_b':(0,36,12,35,20,20),
 'out_a':(119,5,12,35,20,20),'out_b':(119,36,12,35,20,20),
 'module_a':(39,3,5,72,28,13.6),'module_b':(39,33,5,72,28,13.6),
 'screen':(0,64,0,154,1,38),'battery_plus':(14,68,2,60,30,22),
 'battery_minus':(80,68,2,60,30,22),'switch':(70,0,24,16,15,12)}
def overlap(a,b):return all(min(a[i]+a[i+3],b[i]+b[i+3])-max(a[i],b[i])>1e-8 for i in range(3))
collisions=[(k,l) for (k,a),(l,b) in itertools.combinations(parts.items(),2) if overlap(a,b)]
outside=[k for k,a in parts.items() if any(a[i]<0 or a[i]+a[i+3]>[154,100,38][i]+1e-8 for i in range(3))]
assert not collisions and not outside,(collisions,outside)
Path('HYBRIDE-ENCOMBREMENTS.json').write_text(json.dumps({'unit':'mm','outer':[160,106,42], 'inner':[154,100,38], 'reserved_envelopes':parts,'collisions':collisions,'outside':outside,'limitations':'Approximate reserved volumes, not component CAD; wiring / fasteners / clearances / exact wall thickness and jack drills require physical validation. Front switch not in face template.'},indent=2))
def svg_start(w,h):
 return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}"><style>text{{font-family:Arial,sans-serif;font-size:3px;fill:#000}}.box{{fill:none;stroke:#000;stroke-width:.35}}.aux{{fill:none;stroke:#555;stroke-width:.25;stroke-dasharray:1.5 1}}.cross{{fill:none;stroke:#000;stroke-width:.25}}</style>'
def rect(x,y,w,h,cl='box'):return f'<rect class="{cl}" x="{x}" y="{y}" width="{w}" height="{h}"/>'
def t(x,y,s):return f'<text x="{x}" y="{y}">{s}</text>'
def cross(x,y):return f'<path class="cross" d="M{x-2} {y}h4 M{x} {y-2}v4"/><circle class="cross" cx="{x}" cy="{y}" r="1.5"/>'
s=svg_start(180,135)+t(10,5,'HYBRIDE — fond / 1:1 — imprimer 100 %, pas de mise à l’échelle')
s+=rect(10,8,160,106)+rect(13,11,154,100,'aux')
for k,(x,y,z,w,h,d) in parts.items():
 if k=='switch':continue
 s+=rect(13+x,11+y,w,h,'aux')+t(14+x,15+y,k)
for y in [3,33]:
 for dx in [3,69]:
  for dy in [3,25]:
   s+=cross(13+39+dx,11+y+dy)
s+='<path class="cross" d="M10 121h100m-100 -2v4m100 -4v4"/>'+t(10,127,'Étalon 100 mm — contrôler à la règle. Centres vis des plaques à confirmer sur pièces.')
s+=t(10,132,'Les rectangles pointillés sont des réserves, pas des lignes de découpe.')+'</svg>'
Path('HYBRIDE-GABARIT-FOND.svg').write_text(s)
s=svg_start(130,113)+t(10,5,'HYBRIDE — côtés gauche/droit / 1:1 — centres indicatifs')
for y,name in [(9,'Gauche IN A / B'),(55,'Droit OUT A / B')]:
 s+=rect(10,y,106,42)+t(11,y+4,name)
 for x in [18,49]:
  s+=cross(10+x,y+20)
s+='<path class="cross" d="M10 101h100m-100 -2v4m100 -4v4"/>'+t(10,107,'100 mm. Mesurer le diamètre de perçage sur les jacks réels.')+t(10,111,'Orientation : façade avant à gauche sur les deux vues.')+'</svg>'
Path('HYBRIDE-GABARIT-FACES.svg').write_text(s)
print('10 enveloppes nominales, aucune intersection volumique, aucune hors volume ; validation des pièces physiques et câblage à faire.')
