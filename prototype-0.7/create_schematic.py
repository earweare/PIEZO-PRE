from pathlib import Path
from xml.sax.saxutils import escape
W,H=1100,820
p=['<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="221.4mm" viewBox="0 0 1100 820"><style>text{font-family:Arial,sans-serif;fill:#16291f;font-size:15px}.small{font-size:12px}.note{font-size:13px;fill:#53655b}.h{font-size:23px;font-weight:bold}.wire{stroke:#315849;fill:none;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}.comp{fill:#fff;stroke:#315849;stroke-width:2}.box{fill:#f4f6f1;stroke:#a8b7ae;stroke-width:1.2}.j{fill:#315849}</style><rect width="1100" height="820" fill="white"/>']
def line(*xy):p.append('<polyline class="wire" points="'+' '.join(f'{x},{y}' for x,y in xy)+'"/>')
def text(x,y,s,c='',anchor='start'):p.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" class="{c}">{escape(s)}</text>')
def rect(x,y,w,h,cl='comp'):p.append(f'<rect class="{cl}" x="{x}" y="{y}" width="{w}" height="{h}" rx="4"/>')
def j(x,y):p.append(f'<circle class="j" cx="{x}" cy="{y}" r="3.5"/>')
def r(x1,y,x2,label):
 m=(x1+x2)/2; line((x1,y),(m-24,y));rect(m-24,y-6,48,12);line((m+24,y),(x2,y));text(m,y-12,label,'small','middle')
def rv(x,y1,y2,label):
 m=(y1+y2)/2;line((x,y1),(x,m-16));rect(x-6,m-16,12,32);line((x,m+16),(x,y2));text(x+12,m+4,label,'small')
def g(x,y):line((x,y),(x,y+8));line((x-9,y+8),(x+9,y+8));line((x-6,y+12),(x+6,y+12));line((x-3,y+16),(x+3,y+16))
def amp(x,y,name,plus,minus,out):
 p.append(f'<path class="comp" d="M{x} {y-46} L{x} {y+46} L{x+98} {y} Z"/>')
 text(x+10,y-20,f'+ {plus}','small');text(x+10,y+30,f'− {minus}','small');text(x+46,y+4,name,'small','middle');text(x+102,y-10,str(out),'small')
def diodeclamp(x,y,label,details):
 rect(x-42,y,84,38,'box');text(x,y+15,label,'small','middle');text(x,y+29,details,'small','middle')
def cap(x1,y,x2,label):
 m=(x1+x2)/2;line((x1,y),(m-4,y));line((m-4,y-12),(m-4,y+12));line((m+4,y-12),(m+4,y+12));line((m+4,y),(x2,y));text(m,y-18,label,'small','middle')
text(24,32,'PIEZO 0.7 HYBRIDE — deux configurations d’un module','h')
text(24,52,'Les boîtes de protection sont détaillées dans le câblage CSV et le montage. Vert = signal / masse ; alimentation séparée.','note')
# V
rect(22,67,1056,293,'box');text(39,94,'V — amplificateur non-inverseur / montage de départ','h')
text(45,155,'IN TIP / RAW','small');line((48,165),(100,165));j(100,165)
line((100,165),(100,220));diodeclamp(100,220,'TVS','vers châssis')
r(100,165,268,'4,7 kΩ');line((268,165),(410,165));j(268,165);j(348,165)
rv(268,165,270,'10 MΩ');g(268,270)
line((348,165),(348,143));diodeclamp(348,105,'D+ / D−','vers VP / VN')
amp(410,188,'U A',3,2,1);line((410,165),(410,165));line((410,211),(382,211),(382,300));j(382,211);line((382,211),(326,211));rv(326,211,284,'Rg 1 kΩ');g(326,284)
line((508,188),(620,188),(620,300));j(620,188)
r(382,300,620,'Rf 9,09 kΩ');r(620,188,787,'100 Ω');text(798,192,'OUT TIP')
text(755,223,'RING → 100 Ω → AGND','small');text(755,244,'SLEEVE → châssis','small')
text(755,273,'U B neutralisé : 5 → AGND','small');text(755,292,'6 ↔ 7, sortie 7 non raccordée','small')
text(40,331,'Gain nominal +20 dB ; autres valeurs de Rf fournies ; 0 dB : supprimer Rg et ponter Rf. Masse du capteur → AGND.','note')
# Q
rect(22,372,1056,303,'box');text(39,400,'Q — convertisseur de charge + étage de gain','h')
text(43,490,'IN TIP / RAW','small');line((48,502),(97,502));j(97,502);line((97,502),(97,560));diodeclamp(97,560,'TVS','vers châssis')
r(97,502,259,'1 kΩ');line((259,502),(350,502));j(259,502);line((259,502),(259,550));diodeclamp(259,550,'D1 / D2','vers AGND')
# amp Q minus at lower point; + at upper, feedback route from minus pin upward through x320
amp(350,479,'U A',3,2,1);line((350,456),(315,456));g(315,456)
line((259,502),(303,502));j(303,502)
line((303,502),(303,429),(358,429));cap(358,429,465,'Cf 470 pF');line((465,429),(489,429),(489,479));j(489,479)
line((303,443),(329,443));r(329,443,489,'RfQ 100 MΩ');j(303,443);j(489,443)
line((448,479),(489,479));cap(489,479,600,'470 nF film');line((600,479),(657,479));j(600,479);rv(600,479,568,'330 kΩ');g(600,568)
amp(657,502,'U B',5,6,7);line((657,525),(638,525),(638,620));j(638,550);line((638,550),(697,550));rv(697,550,592,'Rg 1 kΩ');g(697,592)
line((755,502),(846,502),(846,620));j(846,502);r(638,620,846,'Rf 9,09 kΩ');r(846,502,972,'100 Ω');text(978,506,'TIP','small')
text(872,555,'RING → 100 Ω → AGND','small');text(872,574,'SLEEVE → châssis','small');text(40,650,'Le mode Q inverse la phase ; gain dépend de Cp/Cf. Capacité et résistance Cf/RfQ en parallèle au plus près des broches 1–2.','note')
rect(22,686,1056,112,'box');text(39,715,'Commun — les deux modules','h')
text(39,739,'U broche 8 → VP ; U broche 4 → VN. Chaque rail découplé à AGND : 100 nF + 10 µF ; polarité des chimiques à respecter.')
text(39,761,'Deux piles de 9 V avec point milieu STAR, coupure DPST, fusibles, diodes et découplage : voir HYBRIDE-MONTAGE.md.')
text(39,783,'Retour AGND de chaque module au STAR, liaison STAR/châssis unique ; jack IN isolé. Pas de phantom 48 V.')
p.append('</svg>');Path('HYBRIDE-SCHEMAS.svg').write_text(''.join(p))
