#!/usr/bin/env python3
"""Editable KiCad schematic generated from the explicit component connectivity.
Labels avoid ambiguous crossings; assembly selectors shown as actual components.
"""
import json,uuid,re,os
from pathlib import Path
D=Path(__file__).parent
records=json.loads((D/'layout.json').read_text())['parts']
project='PIEZO-PRE-0.6-PRO'
def uid(k):return str(uuid.uuid5(uuid.NAMESPACE_URL,'piezo-pre-0.6-pro/'+str(k)))
root=uid('sheet'); ids={}
def Q(x):return json.dumps(str(x),ensure_ascii=False)
def eff(size=1.27,hide=False,justify=''):
 return f'(effects (font (size {size} {size}))'+(' (hide yes)' if hide else '')+(f' (justify {justify})' if justify else '')+')'
def prop(k,v,x,y,hide=False,size=1.27):return f'(property {Q(k)} {Q(v)} (at {x:.2f} {y:.2f} 0) {eff(size,hide)})'
def pin(num,name,x,y,a,typ='passive',ln=2.54):
 return f'(pin {typ} line (at {x:.2f} {y:.2f} {a}) (length {ln}) (name {Q(name)} {eff(1.0)}) (number {Q(num)} {eff(.85)}))'
def poly(points):
 return '(polyline (pts '+' '.join(f'(xy {x} {y})' for x,y in points)+') (stroke (width 0.254) (type default)) (fill (type none)))'
defs={}
def define(name,ref,graphics,pins,show_names=False):
 # pins = (number,name,x,y,angle,type,length)
 symbol=f'(symbol "PIEZO_PRO:{name}" '+('' if show_names else '(pin_names (offset 0) (hide yes))')+('' if name.startswith('Conn') or name in ('OPA1655','LT3045','LT3094') else ' (pin_numbers (hide yes))')+' (exclude_from_sim no) (in_bom yes) (on_board yes) '
 symbol+=prop('Reference',ref,0,3.8)+prop('Value',name,0,-3.8)+prop('Footprint','',0,0,True)+prop('Datasheet','',0,0,True)
 symbol+=f'(symbol "{name}_0_1" {graphics}) (symbol "{name}_1_1" '+''.join(pin(*p) for p in pins)+'))'
 if name=='MountingHole':symbol=symbol.replace('(in_bom yes)','(in_bom no)')
 defs[name]=(symbol,pins)
left=('1','',-5.08,0,0,'passive',2.54);right=('2','',5.08,0,180,'passive',2.54)
define('R','R',poly([(-2.54,-1.02),(-2.54,1.02),(2.54,1.02),(2.54,-1.02),(-2.54,-1.02)]),[left,right])
define('C','C',poly([(-.75,-1.9),(-.75,1.9)])+poly([(.75,-1.9),(.75,1.9)]),[('1','',-5.08,0,0,'passive',4.33),('2','',5.08,0,180,'passive',4.33)])
define('BAS116','D',poly([(-2,-1.65),(-2,1.65),(1.2,0),(-2,-1.65)])+poly([(1.2,-1.65),(1.2,1.65)]),[('1','A',-5.08,0,0,'passive',3.08),('3','K',5.08,0,180,'passive',3.88),('2','NC',0,-5.08,90,'no_connect',2.54)])
define('TVS','D',poly([(-2,-1.65),(-2,1.65),(1.2,0),(-2,-1.65)])+poly([(2,-1.65),(2,1.65),(-1.2,0),(2,-1.65)]),[left,right])
define('ZENER','D',poly([(2,-1.65),(2,1.65),(-1.2,0),(2,-1.65)])+poly([(-1.2,-1.65),(-1.2,1.65),(-1.8,1.65)]),[('1','K',-5.08,0,0,'passive',2.54),('2','A',5.08,0,180,'passive',2.54)])
define('OPA1655','U',poly([(-5.08,5.08),(-5.08,-5.08),(5.08,0),(-5.08,5.08)]),[
 ('2','-',-7.62,2.54,0,'input',2.54),('3','+',-7.62,-2.54,0,'input',2.54),('6','OUT',7.62,0,180,'output',2.54),
 ('7','V+',0,7.62,270,'power_in',5.08),('4','V-',0,-7.62,90,'power_in',5.08),
 ('1','NC',2.54,7.62,270,'no_connect',2.54),('5','NC',5.08,-7.62,90,'no_connect',2.54),('8','NC',5.08,7.62,270,'no_connect',2.54)],True)
for count in [1,2,3,6]:
 pins=[]
 for i in range(count):
  y=(count-1)*1.27-i*2.54
  pins.append((str(i+1),'',-5.08,y,0,'passive',2.54))
 top=count*1.27
 define('Conn'+str(count),'J',poly([(-2.54,-top),(-2.54,top),(2.54,top),(2.54,-top),(-2.54,-top)]),pins)
define('ConnPower','J',poly([(-2.54,-3.81),(-2.54,3.81),(2.54,3.81),(2.54,-3.81),(-2.54,-3.81)]),[('1','+9V',-5.08,2.54,0,'power_out',2.54),('2','GND',-5.08,0,0,'passive',2.54),('3','-9V',-5.08,-2.54,0,'power_out',2.54)])
define('MountingHole','H','(circle (center 0 0) (radius 1.8) (stroke (width 0.254) (type default)) (fill (type none)))',[])
define('LT3045','U',poly([(-10.16,-10.16),(-10.16,10.16),(10.16,10.16),(10.16,-10.16),(-10.16,-10.16)]),[('1', 'IN', -12.7, 7.62, 0, 'passive', 2.54), ('2', 'IN', -12.7, 5.08, 0, 'passive', 2.54), ('3', 'IN', -12.7, 2.54, 0, 'passive', 2.54), ('4', 'EN', -12.7, 0.0, 0, 'passive', 2.54), ('5', 'PG', -12.7, -2.54, 0, 'passive', 2.54), ('6', 'ILIM', -12.7, -5.079999999999999, 0, 'passive', 2.54), ('7', 'PGFB', -12.7, -7.62, 0, 'passive', 2.54), ('8', 'SET', 12.7, 7.62, 180, 'passive', 2.54), ('9', 'GND', 12.7, 5.08, 180, 'passive', 2.54), ('10', 'OUTS', 12.7, 2.54, 180, 'passive', 2.54), ('11', 'OUT', 12.7, 0.0, 180, 'power_out', 2.54), ('12', 'OUT', 12.7, -2.54, 180, 'passive', 2.54), ('13', 'EP GND', 12.7, -5.079999999999999, 180, 'passive', 2.54)],True)
define('LT3094','U',poly([(-10.16,-10.16),(-10.16,10.16),(10.16,10.16),(10.16,-10.16),(-10.16,-10.16)]),[('1', 'IN', -12.7, 7.62, 0, 'passive', 2.54), ('2', 'IN', -12.7, 5.08, 0, 'passive', 2.54), ('3', 'EN', -12.7, 2.54, 0, 'passive', 2.54), ('4', 'PG', -12.7, 0.0, 0, 'passive', 2.54), ('5', 'PGFB', -12.7, -2.54, 0, 'passive', 2.54), ('6', 'ILIM', -12.7, -5.079999999999999, 0, 'passive', 2.54), ('7', 'VIOC', -12.7, -7.62, 0, 'passive', 2.54), ('8', 'SET', 12.7, 7.62, 180, 'passive', 2.54), ('9', 'GND', 12.7, 5.08, 180, 'passive', 2.54), ('10', 'OUTS', 12.7, 2.54, 180, 'passive', 2.54), ('11', 'OUT', 12.7, 0.0, 180, 'power_out', 2.54), ('12', 'OUT', 12.7, -2.54, 180, 'passive', 2.54), ('13', 'EP IN', 12.7, -5.079999999999999, 180, 'passive', 2.54)],True)
define('JP','JP','(circle (center -2.54 0) (radius .75) (stroke (width .254) (type default)) (fill (type none)))(circle (center 2.54 0) (radius .75) (stroke (width .254) (type default)) (fill (type none)))',[left,right])
places={}
for n,b in [(100,10),(200,300)]:
 rows=[['J1','R1','R2','R3','R4','C1'],['','U1','D1','D2','D3','D4'],['R5','R6','C2','C3','C4','R7'],['','U2','R8','R9','R10','R11'],['JP1','JP2','JP3','R12','R13','J2'],['C5','C6','C7','C8','','']]
 for ri,row in enumerate(rows):
  for ci,z in enumerate(row):
   if not z:continue
   j=2 if z.startswith('JP') else 1; places[z[:j]+str(n+int(z[j:]))]=(35+ci*47,b+[29,59,91,122,151,176][ri])
 for i,rr in enumerate([['R21','C21','R22','R23','C22','C23','C24'],['R25','C25','R26','R27','C26','C27','C28']]):
  places['U'+str(n+3+i)]=(355,b+55+i*77)
  for j,z in enumerate(rr):
   places[z[0]+str(n+int(z[1:]))]=(424+(j%3)*49,b+29+i*77+(j//3)*25)
 places['R'+str(n+19)]=(525,b+176)
 # extras deliberately grouped in two rows on right, on A1 page
 extras=['D5','D6','J3','J4','R31','R32','R33','R34','D7','R35','R36','R37','R38','D8']
 for j,z in enumerate(extras):places[z[0]+str(n+int(z[1:]))]=(600+(j%4)*55,b+29+(j//4)*40)
places.update({'J1':(320,566),'H1':(30,566),'H2':(55,566),'H3':(80,566),'H4':(105,566)})
def label(n,x,y,a=0):
 return f'(label {Q(n)} (at {x:.3f} {y:.3f} {a}) {eff(1.1,False,"left bottom" if a==0 else "right bottom")} (uuid "{uid("label"+n+str(x)+str(y))}"))'
def wire(a,b,k):
 return f'(wire (pts (xy {a[0]:.3f} {a[1]:.3f}) (xy {b[0]:.3f} {b[1]:.3f})) (stroke (width 0) (type default)) (uuid "{uid("wire"+k)}"))'
def note(t,x,y,size=2):
 return f'(text {Q(t)} (at {x} {y} 0) {eff(size,False,"left")} (uuid "{uid("text"+t)}"))'
out=[f'(kicad_sch (version 20250114) (generator "eeschema") (generator_version "10.0") (uuid "{root}") (paper "A1") (title_block (title "PIEZO PRE 0.6 PRO / P2 — dual mono + LDO") (date "2026-12-28") (rev "P2") (comment 1 "Prototype; lab + mechanical qualification pending"))']
out.append('(lib_symbols '+' '.join(v[0] for v in defs.values())+')')
out += [note('CANAL A — analogique',15,17,2.4),note('A — régulation ±12 V',324,17,2.4),note('CANAL B — analogique',15,300,2.4),note('B — régulation ±12 V',324,300,2.4),note('V : R1 + D1/D2 + R5 ; R3 = Rbias, R4 = 0R. Q : R2 + D3/D4 + C1 + R6 ; R3 = 0R, R4 = Rf.',15,250,1.35),note('Mode par population, hors tension. JP1=0, JP2=10, JP3=20 dB; tous ouverts=30. Un seul pont. RSET 120k (12V).',15,550,1.35),note('J1 raw P / STAR / raw N. Aucun convertisseur ni USB sur le circuit audio. EP négatif = VIN.',15,578,1.35),note('PROTECTION + SUPERVISION A',585,17,2.4),note('PROTECTION + SUPERVISION B',585,307,2.4),note('D5 ou D6 (un seul). J3 vers châssis au connecteur, pas vers masse audio. D7/D8 écrêtage rails. J4 PG+ et PG-.',585,205,1.35)]
for ref,v,foot,*other in records:
 ns={k:v for k,v in other[-1].items() if v};x,y=places[ref];x=round(x/1.27)*1.27;y=round(y/1.27)*1.27;typ=('LT3045' if ref.endswith('03') else 'LT3094' if ref.endswith('04') else 'OPA1655') if ref.startswith('U') else ('TVS' if int(ref[1:])%100 in (5,6) else 'ZENER' if int(ref[1:])%100 in (7,8) else 'BAS116') if ref.startswith('D') else 'MountingHole' if ref.startswith('H') else 'JP' if ref.startswith('JP') else 'Conn'+str(len(ns)) if ref.startswith('J') else 'C' if ref.startswith('C') else 'R'
 _,pins=defs[typ]; sid=uid('sym'+ref);ids[ref]=sid
 dnp='yes' if ref in ['R102','R202','R106','R206','C101','C201','D103','D104','D203','D204','D106','D206'] else 'no'; inbom='no' if ref.startswith('H') else 'yes'
 out.append(f'(symbol (lib_id "PIEZO_PRO:{typ}") (at {x} {y} 0) (unit 1) (exclude_from_sim no) (in_bom {inbom}) (on_board yes) (dnp {dnp}) (uuid "{sid}") '+prop('Reference',ref,x+12 if typ in ('OPA1655','LT3045','LT3094') else x,y-14 if typ in ('OPA1655','LT3045','LT3094','Conn6') else y-6)+prop('Value',v,x+12 if typ in ('OPA1655','LT3045','LT3094') else x,y+14 if typ in ('OPA1655','LT3045','LT3094','Conn6') else y+8 if typ=='BAS116' else y+5,size=1.05)+prop('Footprint',foot,x,y,True)+prop('Datasheet','',x,y,True)+''.join(f'(pin "{pin[0]}" (uuid "{uid("pin"+ref+pin[0])}"))' for pin in pins)+f'(instances (project "{project}" (path "/{root}" (reference "{ref}") (unit 1)))))')
 for num,name,dx,dy,a,et,ln in pins:
  px,py=x+dx,y-dy
  if num not in ns:
   out.append(f'(no_connect (at {px:.3f} {py:.3f}) (uuid "{uid("nc"+ref+num)}"))')
   continue
  n=ns[num]
  if a==0:ex,ey=px-7.62,py;ang=0
  elif a==180:ex,ey=px+7.62,py;ang=0
  elif a==270:ex,ey=px,py-2.54;ang=0
  else:ex,ey=px,py+2.54;ang=0
  out.extend([wire((px,py),(ex,ey),ref+num),label(n,ex,ey,ang)])
out.append('(sheet_instances (path "/" (page "1"))) (embedded_fonts no))')
(D/(project+'.kicad_sch')).write_text('\n'.join(out))
# export separate source symbol library; lib symbols use library prefix only when embedded.
(D/'PIEZO_PRO.kicad_sym').write_text('(kicad_symbol_lib (version 20231120) (generator kicad_symbol_editor) '+ ' '.join(v[0].replace('symbol "PIEZO_PRO:','symbol "',1) for v in defs.values())+')')
(D/'sym-lib-table').write_text('(sym_lib_table (version 7) (lib (name "PIEZO_PRO") (type "KiCad") (uri "${KIPRJMOD}/PIEZO_PRO.kicad_sym") (options "") (descr "PRO P1")))\n')
(D/'symbol_ids.json').write_text(json.dumps({'root':root,'refs':ids},indent=2))
