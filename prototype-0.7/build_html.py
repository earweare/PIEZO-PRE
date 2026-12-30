"""Regenerate the two self-contained HTML pages from freshly computed JSON."""
from pathlib import Path
import json
d = Path(__file__).parent
for template, data, placeholder, target in [
    ('template.html', 'data.json', '__DATA__', 'PIEZO-PRE-0.7-LAB.html'),
    ('hybrid-ui.html', 'hybride-data.json', '__HYBRID__', 'PIEZO-PRE-0.7-HYBRIDE.html'),
]:
    html = (d / template).read_text(encoding='utf-8')
    content = (d / data).read_text(encoding='utf-8')
    assert html.count(placeholder) == 1, (template, placeholder)
    json.loads(content)
    (d / target).write_text(html.replace(placeholder, content), encoding='utf-8')
    print(target)
