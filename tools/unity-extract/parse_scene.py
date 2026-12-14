import sys, re, json, os, collections
root, scene = sys.argv[1], sys.argv[2]
g2p = {}
for d, _, fs in os.walk(os.path.join(root, 'Assets')):
    for fn in fs:
        if fn.endswith('.meta'):
            m = re.search(r'guid: ([0-9a-f]{32})', open(os.path.join(d, fn), errors='ignore').read())
            if m: g2p[m.group(1)] = fn[:-5]
txt = open(scene, errors='ignore').read()
parts = re.split(r'\n--- !u!(\d+) &(\d+)( stripped)?', txt)
O = {}
for i in range(1, len(parts), 4):
    body = parts[i+3]; typ = body.split(':', 1)[0].strip()
    O[parts[i+1]] = (typ, body, bool(parts[i+2]))
LAYERS = ['Default','TransparentFX','Ignore Raycast','Player','Water','UI','Ground','HookingPlatform','Wall','PlayerInvincible','HookingGround','DamagedGround','Enemy','EnemyFoot','EnemyBullet','PlayerHook','PlayerWallChecker','PlayerGroundChecker','InteractableInvoker','Boss','BossWeakness','BossAttack','CeilingChecker','PlayerGrabing','BossGroggy','DeadZone','Confiner']
def v(body, key):
    m = re.search(key + r': \{x: (-?[\d.e-]+), y: (-?[\d.e-]+)(?:, z: (-?[\d.e-]+))?', body)
    return [float(m.group(1)), float(m.group(2))] if m else None
def fid(body, key):
    m = re.search(key + r': \{fileID: (-?\d+)', body); return m.group(1) if m else '0'
# transforms
TR = {}
for k, (t, b, s) in O.items():
    if t in ('Transform', 'RectTransform') and not s:
        TR[k] = dict(go=fid(b, 'm_GameObject'), pos=v(b, 'm_LocalPosition') or [0,0], scl=v(b, 'm_LocalScale') or [1,1], par=fid(b, 'm_Father'))
def world(tk, depth=0):
    t = TR.get(tk)
    if not t or depth > 40: return [0,0],[1,1]
    if t['par'] == '0': return t['pos'][:], t['scl'][:]
    pp, ps = world(t['par'], depth+1)
    return [pp[0]+t['pos'][0]*ps[0], pp[1]+t['pos'][1]*ps[1]], [ps[0]*t['scl'][0], ps[1]*t['scl'][1]]
go2tr = {t['go']: k for k, t in TR.items()}
res = dict(colliders=[], prefabs=[])
for k, (t, b, s) in O.items():
    if t in ('BoxCollider2D','CapsuleCollider2D','PolygonCollider2D','EdgeCollider2D','CircleCollider2D') and not s:
        go = fid(b, 'm_GameObject'); gb = O.get(go, ('', '', 0))[1]
        name = (re.search(r'm_Name: (.*)', gb) or [None, '?'])[1]; layer = int((re.search(r'm_Layer: (\d+)', gb) or [0, 0])[1])
        p, sc = world(go2tr.get(go, ''))
        off = v(b, 'm_Offset') or [0,0]; size = v(b, 'm_Size') or [0,0]
        trig = (re.search(r'm_IsTrigger: (\d)', b) or [0,'0'])[1] == '1'
        res['colliders'].append(dict(type=t, name=name.strip(), layer=LAYERS[layer] if layer < len(LAYERS) else layer, trigger=trig,
            x=round(p[0]+off[0]*sc[0],3), y=round(p[1]+off[1]*sc[1],3), w=round(abs(size[0]*sc[0]),3), h=round(abs(size[1]*sc[1]),3)))
    if t == 'PrefabInstance':
        src = re.search(r'm_SourcePrefab: \{fileID: \d+, guid: ([0-9a-f]+)', b)
        name = g2p.get(src.group(1), '?') if src else '?'
        mods = re.findall(r'propertyPath: (m_LocalPosition\.[xy]|m_Name|m_LocalScale\.[xy])\n\s+value: (.*)', b)
        d = {}
        for pp, val in mods: d.setdefault(pp, val.strip())
        par = fid(b, 'm_TransformParent'); pp_, ps_ = world(par) if par != '0' else ([0,0],[1,1])
        x = float(d.get('m_LocalPosition.x', 0) or 0); y = float(d.get('m_LocalPosition.y', 0) or 0)
        res['prefabs'].append(dict(prefab=name, name=d.get('m_Name', ''), x=round(pp_[0]+x*ps_[0],3), y=round(pp_[1]+y*ps_[1],3)))
print('colliders by layer:', collections.Counter(c['layer'] for c in res['colliders']).most_common())
print('prefab instances:', collections.Counter(p['prefab'] for p in res['prefabs']).most_common())
if len(sys.argv) > 3: json.dump(res, open(sys.argv[3], 'w'), indent=0)
