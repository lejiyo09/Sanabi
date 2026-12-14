import sys, re, json, os, collections
root = sys.argv[1]; scene = sys.argv[2]
# guid -> asset path from .meta files
g2p = {}
for d, _, fs in os.walk(os.path.join(root, 'Assets')):
    for fn in fs:
        if fn.endswith('.meta'):
            with open(os.path.join(d, fn), errors='ignore') as fh:
                m = re.search(r'guid: ([0-9a-f]{32})', fh.read())
                if m: g2p[m.group(1)] = os.path.relpath(os.path.join(d, fn[:-5]), root)
txt = open(scene, errors='ignore').read()
# split into YAML docs
docs = re.split(r'\n--- !u!(\d+) &(\d+)', txt)
objs = {}
for i in range(1, len(docs), 3):
    objs[docs[i+1]] = (docs[i], docs[i+2])
out = []
for fid, (cls, body) in objs.items():
    if not body.lstrip().startswith('Tilemap:'): continue
    go = re.search(r'm_GameObject: \{fileID: (\d+)\}', body).group(1)
    gobody = objs.get(go, ('', ''))[1]
    name = re.search(r'm_Name: (.*)', gobody); layer = re.search(r'm_Layer: (\d+)', gobody)
    tiles = re.findall(r'- first: \{x: (-?\d+), y: (-?\d+), z: -?\d+\}\n\s+second:\n\s+serializedVersion: 2\n\s+m_TileIndex: (\d+)', body)
    arr_sec = body.split('m_TileAssetArray:')[1].split('m_TileSpriteArray:')[0]
    arr = re.findall(r'm_RefCount: (\d+)\n\s+m_Data: \{fileID: (-?\d+)(?:, guid: ([0-9a-f]+))?', arr_sec)
    assets = [(g2p.get(g, 'MISSING:'+str(g)) if g else None) for _, _, g in arr]
    cnt = collections.Counter(int(t[2]) for t in tiles)
    xs = [int(t[0]) for t in tiles]; ys = [int(t[1]) for t in tiles]
    print(f'Tilemap "{name.group(1) if name else "?"}" layer={layer.group(1) if layer else "?"} tiles={len(tiles)} x[{min(xs)},{max(xs)}] y[{min(ys)},{max(ys)}]')
    byasset = collections.Counter()
    for idx, c in cnt.items(): byasset[assets[idx] if idx < len(assets) else '?'] += c
    for a, c in byasset.most_common(): print(f'   {c:6d}  {a}')
    out.append(dict(name=name.group(1) if name else '', layer=int(layer.group(1)) if layer else -1,
                    tiles=[[int(x), int(y), int(i)] for x, y, i in tiles], assets=assets))
if len(sys.argv) > 3: json.dump(out, open(sys.argv[3], 'w'))
