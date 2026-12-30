from pathlib import Path
import json
d=Path(__file__).parent
s=(d/'template.html').read_text();p=(d/'data.json').read_text()
assert s.count('__DATA__')==1
json.loads(p)
(d/'PIEZO-PRE-0.8-MUDHAR.html').write_text(s.replace('__DATA__',p))
