"""Regenerate the README figure from the model-level estimates, using Python alone."""
from pathlib import Path
import csv
root = Path(__file__).resolve().parents[1]
labels = dict(roberta='RoBERTa', deberta='DeBERTa', phi='Phi-4 mini', qwen='Qwen3', olmo='OLMo 3')
with (root / 'scope/summary.csv').open() as f:
    values = {r['model']:float(r['within_voice_estimated'])*100 for r in csv.DictReader(f)}
assert values.keys() == labels.keys()
svg = ['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 354" width="920" height="354" role="img" aria-labelledby="title desc">
<title id="title">How often did two decisions go to different actors?</title>
<desc id="desc">All five models estimate a share below the designed 50 percent in the controlled passages. Values include fair tie breaking.</desc>
<rect width="920" height="354" rx="16" fill="#f5f7f8"/>
<g font-family="Arial, Helvetica, sans-serif" fill="#152c3a">
<text x="28" y="40" font-size="23" font-weight="bold">Two different decision makers</text>
<text x="28" y="68" font-size="16" fill="#425866">Estimated share within each speaker · 1,024 paired answers per model</text>
<text x="878" y="40" text-anchor="end" font-size="18" font-weight="bold" fill="#9c431d">Actual share  50%</text>''']
for tick in range(0,51,10):
    x = 184 + 13*tick
    svg.append(f'<path d="M{x} 96V302" stroke="#ced7db" stroke-width="1"/>')
    svg.append(f'<text x="{x}" y="331" font-size="15" text-anchor="middle" fill="#415767">{tick}%</text>')
for i,(m,label) in enumerate(labels.items()):
    y = 115 + i*42
    end = 184 + values[m]*13
    svg.extend([
        f'<text x="28" y="{y+6}" font-size="18">{label}</text>',
        f'<rect x="184" y="{y-13}" rx="4" width="{end-184:.3f}" height="26" fill="#10685f"/>',
        f'<text x="{end-11:.3f}" y="{y+5.5}" text-anchor="end" fill="#ffffff" font-weight="bold" font-size="16">{values[m]:.1f}%</text>'
    ])
svg.append('<path d="M834 85V305" stroke="#b5532c" stroke-width="3" stroke-dasharray="6 4"/></g></svg>')
(root / 'docs/authority.svg').write_text(chr(10).join(svg)+chr(10))
