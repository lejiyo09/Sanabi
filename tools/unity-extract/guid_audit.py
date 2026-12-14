#!/usr/bin/env python3
"""Audit every external GUID reference in a Unity project checkout.

Usage:
  python3 -I guid_audit.py <unity_project_root> <out_dir> [package_guids.json]

Collects every {fileID, guid, type} reference in the project's YAML assets, resolves GUIDs that
are defined inside the checkout (via .meta files), and reports the rest:
  - builtin  : Unity built-in resources (fixed GUIDs)
  - package  : GUID found in a Unity package source (only if package_guids.json is given; that file
               is produced by package_guids.py from the real package sources)
  - missing  : defined nowhere available -> asset that was not committed
For every missing GUID it records referencing file, owning object, property, fileID, type, count,
the asset type inferred from fileID/type/property, and whether the reference is live (reachable
from a build scene, a Resources folder or ProjectSettings) or not.

Outputs (in out_dir):
  missing_asset_guids.txt, missing_asset_guid_index.csv, missing_tile_sprite_map.csv,
  guid_audit.json (everything, for the report)
Nothing here invents names: names in the output are only ever names that exist in the project
files (object names, clip names, property names, strings in code).
"""
import collections, csv, json, os, re, sys

BUILTIN = {
    '0000000000000000e000000000000000': 'Unity builtin resources (unity default resources)',
    '0000000000000000f000000000000000': 'Unity builtin extra resources',
    '0000000000000000d000000000000000': 'Unity builtin (editor resources)',
}
REF = re.compile(r'\{fileID: (-?\d+), guid: ([0-9a-f]{32}), type: (\d+)\}')
DOC = re.compile(r'^--- !u!(\d+) &(-?\d+)( stripped)?$')

# fileID conventions of Unity's main-object local IDs (classID * 100000)
MAIN_FILEID = {
    11500000: 'MonoScript', 2800000: 'Texture2D', 8300000: 'AudioClip', 21300000: 'Sprite',
    2100000: 'Material', 100100000: 'Prefab', 7400000: 'AnimationClip', 9100000: 'AnimatorController',
    12800000: 'Font', 4800000: 'Shader', 2400000: 'AudioMixer', 6200000: 'PhysicsMaterial2D',
    11400000: 'ScriptableObject/.asset', 10200000: 'Cubemap', 2900000: 'TextAsset(other)',
    4900000: 'TextAsset', 4300000: 'Mesh', 15600000: 'TerrainData', 1000000: 'GameObject',
}


def read(path):
    with open(path, 'rb') as fh:
        raw = fh.read()
    for enc in ('utf-8', 'cp949', 'latin-1'):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            pass


def guid_paths(root):
    g2p = {}
    for d, _, files in os.walk(os.path.join(root, 'Assets')):
        for fn in files:
            if fn.endswith('.meta'):
                p = os.path.join(d, fn)
                m = re.search(r'^guid: ([0-9a-f]{32})', read(p), re.M)
                if m:
                    g2p[m.group(1)] = os.path.relpath(p[:-5], root)
    return g2p


def yaml_files(root):
    out = []
    for top in ('Assets', 'ProjectSettings'):
        for d, _, files in os.walk(os.path.join(root, top)):
            for fn in files:
                if fn.endswith('.meta'):
                    continue
                p = os.path.join(d, fn)
                with open(p, 'rb') as fh:
                    head = fh.read(5)
                if head == b'%YAML':
                    out.append(p)
    return out


def indent(s):
    return len(s) - len(s.lstrip(' '))


def property_of(lines, i):
    """Human-readable property path for the reference on line i (from the YAML itself)."""
    line = lines[i]
    key = line.split('{', 1)[0].strip().lstrip('- ').rstrip(':').strip()
    # prefab-instance override: '  objectReference: {...}' preceded by propertyPath
    if key == 'objectReference':
        for j in range(i - 1, max(-1, i - 4), -1):
            m = re.match(r'\s*propertyPath: (.*)', lines[j])
            if m:
                return 'override:' + m.group(1).strip()
    # animation PPtr curve key: find attribute/path of the enclosing curve
    if key == 'value':
        attr = path = None
        for j in range(i + 1, min(len(lines), i + 400)):
            m = re.match(r'\s*attribute: (.*)', lines[j])
            if m and attr is None:
                attr = m.group(1).strip()
            m = re.match(r'\s*path: (.*)', lines[j])
            if m and path is None:
                path = m.group(1).strip()
            if attr is not None and path is not None:
                break
            if re.match(r'\s*- curve:', lines[j]) or re.match(r'\s{2}m_\w+:', lines[j]):
                break
        if attr:
            return 'anim:%s@%s' % (attr, path or '')
    # walk up by indentation to build parent.key
    parts = [key] if key else []
    ind = indent(line)
    if line.lstrip().startswith('-'):
        ind += 1  # Unity writes sequence items at the SAME indent as their parent key
    for j in range(i - 1, -1, -1):
        l = lines[j]
        if not l.strip():
            continue
        if l.startswith('---'):
            break
        li = indent(l)
        if li < ind and re.match(r'\s*-?\s*[\w\[\]. ]+:\s*$', l):
            parts.insert(0, l.strip().lstrip('- ').rstrip(':'))
            ind = li
            if li <= 2:
                break
    return '.'.join(p for p in parts if p)


def infer_kind(fid, typ, prop):
    p = prop.lower()
    if fid in MAIN_FILEID and not (fid == 11400000 and 'tileassetarray' in p):
        k = MAIN_FILEID[fid]
        basis = 'fileID %d' % fid
        if fid == 11400000 and 'tileassetarray' in p:
            pass
        return k, basis
    if 'm_tileassetarray' in p:
        return 'Tile asset (TileBase .asset)', 'Tilemap.m_TileAssetArray'
    if 'm_tilespritearray' in p or 'm_sprite' in p or 'sprite' in p:
        return 'Sprite (sub-asset of a texture)', 'property %s, fileID %d type %s' % (prop, fid, typ)
    if 'audio' in p or 'clip' in p:
        return 'AudioClip', 'property ' + prop
    if typ == '3':
        return 'sub-asset of an imported file (unknown type)', 'fileID %d type 3' % fid
    return 'unknown', 'fileID %d type %s' % (fid, typ)


def main():
    root, out_dir = sys.argv[1], sys.argv[2]
    pkg = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else {}
    g2p = guid_paths(root)
    p2g = {v: k for k, v in g2p.items()}
    files = yaml_files(root)

    refs = []          # every reference
    edges = collections.defaultdict(set)  # file -> guids it references
    tile_sprite_rows = []
    for path in files:
        rel = os.path.relpath(path, root)
        text = read(path)
        lines = text.split('\n')
        # doc index for owner names
        doc_of_line, docs = [], {}
        cur = None
        for ln in lines:
            m = DOC.match(ln)
            if m:
                cur = m.group(2)
                docs[cur] = {'cls_id': m.group(1), 'stripped': bool(m.group(3)), 'start': len(doc_of_line)}
            doc_of_line.append(cur)
        doc_text = {}
        for k in docs:
            pass
        # doc bodies
        bodies = collections.defaultdict(list)
        for ln, d in zip(lines, doc_of_line):
            bodies[d].append(ln)
        cls_name = {d: (b[1].split(':')[0].strip() if len(b) > 1 else '') for d, b in bodies.items()}

        def owner(d):
            body = '\n'.join(bodies.get(d, []))
            m = re.search(r'm_GameObject: \{fileID: (-?\d+)\}', body)
            if m and m.group(1) in bodies:
                gm = re.search(r'm_Name: (.*)', '\n'.join(bodies[m.group(1)]))
                return gm.group(1).strip() if gm else ''
            m = re.search(r'm_Name: (.*)', body)
            if m:
                return m.group(1).strip()
            if cls_name.get(d) == 'PrefabInstance':
                m = re.search(r'propertyPath: m_Name\n\s+value: (.*)', body)
                return m.group(1).strip() if m else ''
            return ''

        for i, ln in enumerate(lines):
            for m in REF.finditer(ln):
                fid, guid, typ = int(m.group(1)), m.group(2), m.group(3)
                edges[rel].add(guid)
                if guid in g2p:
                    continue
                d = doc_of_line[i]
                prop = property_of(lines, i)
                refcount = None
                if i > 0:
                    rc = re.match(r'\s*- m_RefCount: (\d+)', lines[i - 1])
                    if rc:
                        refcount = int(rc.group(1))
                refs.append(dict(guid=guid, fileID=fid, type=typ, file=rel, yaml_class=cls_name.get(d, ''),
                                 owner=owner(d), prop=prop, refcount=refcount, line=i + 1))

        # tile -> sprite mapping from the Tilemap cache (real data, no guessing)
        for d, b in bodies.items():
            if cls_name.get(d) != 'Tilemap':
                continue
            body = '\n'.join(b)
            tiles = re.findall(r'm_TileIndex: (\d+)\n\s+m_TileSpriteIndex: (\d+)', body)

            def arr(name, nxt):
                sec = body.split(name + ':')[1].split(nxt + ':')[0]
                return re.findall(r'm_RefCount: (\d+)\n\s+m_Data: \{fileID: (-?\d+)(?:, guid: ([0-9a-f]+), type: (\d+))?', sec)
            ta = arr('m_TileAssetArray', 'm_TileSpriteArray')
            sa = arr('m_TileSpriteArray', 'm_TileMatrixArray')
            pairs = collections.Counter(tiles)
            for (ti, si), n in sorted(pairs.items(), key=lambda kv: (int(kv[0][0]), int(kv[0][1]))):
                t = ta[int(ti)]
                s = sa[int(si)]
                tile_sprite_rows.append(dict(scene=rel, tilemap=owner(d), tile_index=int(ti), tile_guid=t[2] or '',
                                             tile_fileID=t[1], tile_refcount=int(t[0]), sprite_index=int(si),
                                             sprite_texture_guid=s[2] or '', sprite_fileID=s[1],
                                             sprite_refcount=int(s[0]), placed_tiles=n))

    # ---------- reachability (live vs not) ----------
    roots = set()
    bs = read(os.path.join(root, 'ProjectSettings', 'EditorBuildSettings.asset'))
    build_scenes = []
    for en, sp in re.findall(r'- enabled: (\d)\n\s+path: (.*)', bs):
        if en == '1':
            roots.add(sp.strip())
            build_scenes.append(sp.strip())
    for f in files:
        rel = os.path.relpath(f, root)
        if '/Resources/' in rel or rel.startswith('ProjectSettings'):
            roots.add(rel)
    reach, stack = set(), list(roots)
    while stack:
        f = stack.pop()
        if f in reach:
            continue
        reach.add(f)
        for g in edges.get(f, ()):
            p = g2p.get(g)
            if p and p not in reach:
                stack.append(p)

    def classify(guid):
        if guid in BUILTIN:
            return 'builtin', BUILTIN[guid]
        if guid in pkg:
            return 'package', pkg[guid]
        return 'missing', ''

    for r in refs:
        r['source_class'], r['source'] = classify(r['guid'])
        live = r['file'] in reach
        if r['refcount'] == 0:
            r['status'] = 'unused (RefCount 0 slot)'
        elif live:
            r['status'] = 'live'
        else:
            r['status'] = 'unused (file not reachable from build)'
        r['kind'], r['kind_basis'] = infer_kind(r['fileID'], r['type'], r['prop'])

    os.makedirs(out_dir, exist_ok=True)
    # per (guid, fileID, type, file, owner, prop) aggregation
    agg = collections.OrderedDict()
    for r in refs:
        k = (r['guid'], r['fileID'], r['type'], r['file'], r['yaml_class'], r['owner'], r['prop'], r['status'])
        if k not in agg:
            agg[k] = dict(r, count=0)
        agg[k]['count'] += 1
    rows = list(agg.values())

    # per-guid summary
    per = collections.OrderedDict()
    for r in rows:
        g = per.setdefault(r['guid'], dict(guid=r['guid'], source_class=r['source_class'], source=r['source'],
                                            kinds=collections.Counter(), files=set(), refs=0, live=0, fileIDs=set(),
                                            owners=collections.Counter(), props=collections.Counter()))
        g['kinds'][r['kind']] += r['count']
        g['files'].add(r['file'])
        g['refs'] += r['count']
        g['fileIDs'].add(r['fileID'])
        if r['status'] == 'live':
            g['live'] += r['count']
        if r['owner']:
            g['owners'][r['owner']] += r['count']
        g['props'][r['prop']] += r['count']

    tile_guids = {t['tile_guid'] for t in tile_sprite_rows if t['tile_guid']}
    tile_tex = {t['sprite_texture_guid'] for t in tile_sprite_rows if t['sprite_texture_guid']}

    def prio(g):
        if g['guid'] in tile_guids:
            return 0
        if g['guid'] in tile_tex:
            return 1
        return 2
    order = sorted((g for g in per.values() if g['source_class'] == 'missing'),
                   key=lambda g: (prio(g), -g['refs'], g['guid']))

    with open(os.path.join(out_dir, 'missing_asset_guids.txt'), 'w') as fh:
        fh.write('# Missing asset GUIDs of 20171193/2D-Project-Sanabi (GUIDs referenced but defined nowhere available)\n')
        fh.write('# Generated by tools/unity-extract/guid_audit.py. Columns: guid<TAB>group<TAB>inferred_kind<TAB>status<TAB>references\n')
        fh.write('# group: tile = Tilemap tile asset, tile-texture = texture holding tile sprites, other = everything else\n')
        fh.write('# status: USED = referenced from a file reachable from a build scene/Resources/ProjectSettings with RefCount>0\n')
        for g in order:
            grp = ['tile', 'tile-texture', 'other'][prio(g)]
            kind = g['kinds'].most_common(1)[0][0]
            fh.write('%s\t%s\t%s\t%s\t%d\n' % (g['guid'], grp, kind, 'USED' if g['live'] else 'UNUSED', g['refs']))

    cols = ['guid', 'source_class', 'source', 'kind', 'kind_basis', 'fileID', 'type', 'file', 'yaml_class',
            'owner', 'prop', 'refcount', 'count', 'status']
    with open(os.path.join(out_dir, 'missing_asset_guid_index.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction='ignore')
        w.writeheader()
        for r in sorted(rows, key=lambda r: (r['source_class'] != 'missing', r['guid'], r['file'], r['line'])):
            w.writerow(r)
    with open(os.path.join(out_dir, 'missing_tile_sprite_map.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(tile_sprite_rows[0].keys()) if tile_sprite_rows else ['none'])
        w.writeheader()
        for t in tile_sprite_rows:
            w.writerow(t)

    summary = dict(
        files_scanned=len(files), build_scenes=build_scenes, reachable_files=len(reach),
        total_refs=sum(1 for _ in refs),
        guids_by_class={c: sum(1 for g in per.values() if g['source_class'] == c) for c in ('builtin', 'package', 'missing')},
        missing=[dict(guid=g['guid'], refs=g['refs'], live=g['live'], kinds=dict(g['kinds']), files=sorted(g['files']),
                      fileIDs=sorted(g['fileIDs']), owners=dict(g['owners'].most_common(8)),
                      props=dict(g['props'].most_common(6)), group=['tile', 'tile-texture', 'other'][prio(g)])
                 for g in order],
        package=[dict(guid=g['guid'], source=g['source'], refs=g['refs'], kinds=dict(g['kinds']),
                      owners=dict(g['owners'].most_common(4))) for g in per.values() if g['source_class'] == 'package'],
        builtin=[dict(guid=g['guid'], refs=g['refs'], kinds=dict(g['kinds'])) for g in per.values() if g['source_class'] == 'builtin'],
        tile_sprite=tile_sprite_rows,
    )
    json.dump(summary, open(os.path.join(out_dir, 'guid_audit.json'), 'w'), indent=1, default=list)
    print('scanned', len(files), 'files; refs to external guids', len(refs), '; distinct external guids', len(per))
    print('by class', summary['guids_by_class'])
    print('tile guids', len(tile_guids), 'tile textures', len(tile_tex), 'tile/sprite pairs', len(tile_sprite_rows))


if __name__ == '__main__':
    main()
