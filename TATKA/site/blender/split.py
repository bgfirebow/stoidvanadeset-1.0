# python split.py shapes.json : one file per design into shapes/ (shapes.json comes from export.js)
import json, os, sys
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shapes'); os.makedirs(D, exist_ok=True)
r = lambda v: round(v, 2) if isinstance(v, float) else [r(x) for x in v] if isinstance(v, list) else {k: r(x) for k, x in v.items()} if isinstance(v, dict) else v
for name, shape in json.load(open(sys.argv[1], encoding='utf-8')).items():
    json.dump(r(shape), open(f'{D}/{name}.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); print(name)
