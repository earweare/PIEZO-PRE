from pathlib import Path
import itertools,json
D=Path(__file__).parent
# Reservations only; real parts and wiring to be confirmed in mockup.
inner=[162,98,42];outer=[168,104,46]
# lower tray includes reserved battery expansion and air clearances, no compression.
boxes={
'PCB':[38,42,21,120,52,1.6],
'IN A':[0,42,19,35,20,20],
'IN B':[0,68,19,35,20,20],
'OUT A':[90,0,19,20,35,20],
'OUT B':[118,0,19,20,35,20],
'BAT':[37,9,2,50,62,12],
'CHARGE':[98,35,2,38,33,12],
'BOOST':[141,65,2,19.05,27.94,12],
'CONTROL':[96,72,2,42,24,12],
'RELAYS':[94,4,2,52,24,11],
'TRAY':[38,41,17,124,57,1],
'SHIELD_BATT':[93,6,0,1,92,16],
'SHIELD_RELAY':[94,30,0,68,1,16],
'SHIELD_CONV':[139,34,0,1,64,16],
'BAT_LID':[36,5,16,57,36,1],
'RELAY_LID':[94,0,15,68,15,1],
'POWER_LID':[94,31,16,68,67,1],
'UPPER_DIV':[97,41,24,1,57,18],
'AB_DIV':[0,67,24,97,1,18],
}
# AB divider conflicts with theoretical jack B body (y starts 68 exactly - OK) and upper divider touches.
def overlap(a,b):return all(min(a[i]+a[i+3],b[i]+b[i+3])-max(a[i],b[i])>1e-6 for i in range(3))
conflicts=[(a,b) for a,b in itertools.combinations(boxes,2) if overlap(boxes[a],boxes[b])]
outside=[k for k,b in boxes.items() if any(b[i]<0 or b[i]+b[i+3]>inner[i]+1e-6 for i in range(3))]
# components from KiCad bounding boxes; heights estimated from actual package family
geo=json.loads((D/'pcb/geometry.json').read_text())
components={r:[x+38,y+42,22.6,w,h,z] for r,val,x,y,w,h,z,dnp in geo['parts'] if not dnp}
cmp_conflicts=[(r,k) for r,b in components.items() for k,v in boxes.items() if k!='PCB' and overlap(b,v)]
assert not conflicts and not outside and not cmp_conflicts,(conflicts,outside,cmp_conflicts)
# cable corridors as reservations, not solid; non-overlap with modules.
corridors={'lowZ_chase':[87,31,2,6,65,13],'coax_A':[35,42,22,6,20,12],'coax_B':[35,68,22,6,20,12]}
(D/'mechanical.json').write_text(json.dumps({'outer_mm':outer,'inner_mm':inner,'boxes':boxes,'components':len(components),'overlap_pairs':conflicts,'outside':outside,'component_collisions':cmp_conflicts,'corridors':corridors,'lower_battery_reserved_height_mm':12,'limitations':'Enveloppes et hauteurs estimées, pas CAO constructeur. Contrôle des pièces, câbles et passages de cloison à faire à blanc. Maquette auxiliaire à router.'},indent=2))
# print A4 1:1, full dimensions of tray and panel drill. Exact hole from actual PCB, jacks provisional.
g=['<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 210 297"><style>text{font-family:Arial;font-size:3px}rect,circle,path{fill:none;stroke:#111;stroke-width:.2}</style><text x="15" y="8" style="font-size:4.7px">PIEZO PRE 0.6 PRO — GABARITS P2</text><text x="15" y="13">Échelle 1:1 ; imprimer à 100 % ; contrôler la barre de 50 mm.</text>']
g+=['<g transform="translate(15 18)"><rect width="162" height="98"/><text x="2" y="5">Plateau intérieur — vue dessus</text><rect x="38" y="42" width="120" height="52"/><text x="41" y="48">PCB 120 × 52</text>']
for x,y in [(41,45),(46,91),(155,45),(155,91)]:g+=[f'<circle cx="{x}" cy="{y}" r="1.1"/><path d="M{x-2} {y}h4 M{x} {y-2}v4"/>']
g+=['<rect x="37" y="9" width="50" height="62" stroke-dasharray="2 2"/><text x="38" y="16">Batterie sous plateau — PAS DE VIS</text><path d="M97 41V98 M0 67H97" stroke-dasharray="1 1"/><text x="100" y="44">Cloison</text></g>']
for name,w,y,holes in [('Gauche',104,127,[(55,'IN A'),(81,'IN B')]),('Avant',168,187,[(103,'OUT A'),(131,'OUT B')])]:
 g+=[f'<g transform="translate(15 {y})"><rect width="{w}" height="46"/><text x="2" y="5">{name} — vue extérieure ; Ø11,2 indicatif à confirmer sur pièces</text>']
 for x,s in holes:g+=[f'<circle cx="{x}" cy="15" r="5.6"/><path d="M{x-3} 15h6 M{x} 12v6"/><text x="{x-6}" y="27">{s}</text>']
 g+=['</g>']
g+=['<path d="M15 248H65 M15 245V251 M65 245V251"/><text x="35" y="255">50 mm</text><text x="15" y="266">Perçages PCB = 2,2 mm. Coques USB et commutateurs à relever sur pièces.</text><text x="15" y="272">Gabarit du plateau à vérifier avant coupe ; pas de vis dans la réservation batterie.</text></svg>']
(D/'GABARIT-1-1.svg').write_text(''.join(g))
print('PASS: ',len(boxes),'enveloppes,',len(components),'composants (hauteurs approximatives)')
