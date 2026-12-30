import json,csv,math,numpy as np
from pathlib import Path
D=Path(__file__).parent
d=json.loads((D/'data.json').read_text());m=d['metrics']
assert len(m)==9955 and len(d['freq'])==49
assert all(np.isfinite(v).all() and len(v)==(57 if k.startswith('M|') else 62) for k,v in m.items())
assert sum(1 for _ in csv.DictReader(open(D/'resultats.csv')))==29700
for k,v in m.items():
 if k.startswith('M|'):continue
 assert v[7]<=v[9]<=v[11]
assert m['BJT|10|100|1|20|10000'][4]>m['FET|10|100|10|20|10000'][4]
assert m['BJT|47|100|1|20|10000'][1]>m['BJT|10|100|1|20|10000'][1]
assert m['DIRECT|10|100|10|20|10000'][6]>m['FET|10|100|10|20|10000'][6]
assert m['BJT|10|100|22|20|10000'][7]==0
print('9 955 AC cases and 29 700 rail cases verified; finite, reference trends, DC stress and headroom monotonicity PASS')
