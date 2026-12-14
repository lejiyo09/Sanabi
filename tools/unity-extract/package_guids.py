#!/usr/bin/env python3
"""Collect GUIDs from real Unity package sources (one directory per package, named <package>@<version>).

Usage: python3 -I package_guids.py <out.json> <pkgdir> [<pkgdir> ...]
Output: {guid: "<package>@<version>:<path inside package>"} - used by guid_audit.py to label
GUIDs that belong to Unity packages instead of to the project's own (uncommitted) assets.
"""
import json, os, re, sys
out = {}
for d in sys.argv[2:]:
    tag = os.path.basename(os.path.normpath(d))
    for root, _, files in os.walk(d):
        if '/.git' in root:
            continue
        for fn in files:
            if fn.endswith('.meta'):
                p = os.path.join(root, fn)
                m = re.search(r'^guid: ([0-9a-f]{32})', open(p, errors='ignore').read(), re.M)
                if m:
                    out.setdefault(m.group(1), '%s:%s' % (tag, os.path.relpath(p[:-5], d)))
json.dump(out, open(sys.argv[1], 'w'), indent=0, sort_keys=True)
print(len(out), 'guids from', len(sys.argv) - 2, 'packages')
