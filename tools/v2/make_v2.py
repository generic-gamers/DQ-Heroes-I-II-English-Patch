# SPDX-License-Identifier: GPL-3.0-or-later
"""Build tool for v2.00: turns the v1.26 release data (and the Japanese RomFS) into
  - the v2.00 release folders (installer, program patch, English text tables, manifest; no game data), and
  - the asset store for the public assets repository (objects/<2>/<sha256>.NNN, content-addressed, shared by both editions).
usage: make_v2.py V126_PATCH_DIR ROMFS OUT_RELEASE_DIR OUT_ASSET_DIR"""
import sys, os, json, glob, hashlib, shutil, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textlib import container, make_entry, apply_entry
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from ld import idx, kt_decompress
OLD, ROMFS, OUTR, OUTA = sys.argv[1:5]
VERSION = '2.00'; DATE = '2026-12-29'
SUB = {'root': '', 'dqh1': 'dqh1', 'dqh2': 'dqh2'}
PART = 25_000_000
REPO = os.environ.get('DQH_ASSETS_REPO', 'generic-gamers/dq-heroes-i-ii-english-patch-assets'); REF = os.environ.get('DQH_ASSETS_REF', 'v' + VERSION)   # v2.00: the commit 1c87ac9c2ce30ecd3ec1a3ccdaeccc8bf48390bb (the session could not push tags)
ASSETS = dict(repo=REPO, ref=REF, url=os.environ.get('DQH_ASSETS_URL', f'https://raw.githubusercontent.com/{REPO}/{REF}'))
OBJ = {}   # sha256 -> dict(size, parts=[sha256...])
def put_object(data):
    h = hashlib.sha256(data).hexdigest()
    if h in OBJ: return h
    d = os.path.join(OUTA, 'objects', h[:2]); os.makedirs(d, exist_ok=True); parts = []
    for k in range(0, max(len(data), 1), PART):
        p = data[k:k+PART]; fn = os.path.join(d, h + '.%03d' % (k//PART+1))
        if not (os.path.exists(fn) and os.path.getsize(fn) == len(p)): open(fn, 'wb').write(p)
        parts.append(hashlib.sha256(p).hexdigest())
    OBJ[h] = dict(size=len(data), parts=parts); return h
for ed in ['Undub', 'Dub']:
    src = os.path.join(OLD, f'DQH_English_v1.26_{ed}'); D = os.path.join(src, 'data')
    man = json.load(open(os.path.join(D, 'manifest.json')))
    dst = os.path.join(OUTR, f'DQH_English_v{VERSION}_{ed}')
    if os.path.exists(dst): shutil.rmtree(dst)
    # everything of the v1.26 folder except the game data
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns('data', '__pycache__'))
    os.makedirs(os.path.join(dst, 'data'))
    tables = []; nm2 = {'version': VERSION, 'variant': man['variant'], 'date': DATE, 'assets': ASSETS, 'archives': {}}
    for nm, sub in SUB.items():
        m = man[nm]; oi = idx(os.path.join(ROMFS, sub, 'LINKDATA.IDX')); ni = idx(os.path.join(D, nm + '.idx'))
        add = b''.join(open(p, 'rb').read() for p in sorted(glob.glob(os.path.join(D, nm + '.add.[0-9]*'))))
        assert hashlib.sha256(add).hexdigest() == m['add_sha256']
        grp = {e: g for g, l in m['groups'].items() for e in l}
        fo = open(os.path.join(ROMFS, sub, 'LINKDATA.BIN'), 'rb'); ents = []
        for e, (a, b) in enumerate(zip(oi, ni)):
            if a == b: continue
            off, size, cs, comp = b; z = add[off - m['orig_bin_size']: off - m['orig_bin_size'] + (cs if comp else size)]
            new = kt_decompress(z) if comp else z
            g = grp[e]
            ent = dict(entry=e, group=g, size=size, comp=comp, sha256=hashlib.sha256(new).hexdigest())
            if g == 'text':
                fo.seek(a[0]); oz = fo.read(a[2] if a[3] else a[1]); old = kt_decompress(oz) if a[3] else oz
                t = make_entry(nm, e, old, new); assert apply_entry(json.loads(json.dumps(t, ensure_ascii=False)), old) == new
                tables.append(t)
            else:
                ent['object'] = put_object(z); ent['stored_size'] = len(z)
            ents.append(ent)
        nm2['archives'][nm] = dict(orig_idx_sha256=m['orig_idx_sha256'], orig_bin_size=m['orig_bin_size'], new_idx_sha256=m['new_idx_sha256'],
                                   new_bin_size=m['new_bin_size'], add_sha256=m['add_sha256'], v103=m.get('v103', []), entries=ents)
    # whole-file movies (English pictures) and Dub movie audio
    nm2['files'] = {}
    for rel, f in man.get('files', {}).items():
        zs = b''.join(open(p, 'rb').read() for p in sorted(glob.glob(os.path.join(D, 'loose', *rel.split('/')) + '.z.[0-9]*')))
        assert hashlib.sha256(zs).hexdigest() == f['z_sha256']
        nm2['files'][rel] = dict(f, object=put_object(zs))
    nm2['dub_movies'] = {}
    for rel, f in man.get('dub_movies', {}).items():
        raw = b''.join(open(p, 'rb').read() for p in sorted(glob.glob(os.path.join(D, 'dub', *rel.split('/')) + '.dqha.[0-9]*')))
        assert hashlib.sha256(raw).hexdigest() == f['dqha_sha256']
        nm2['dub_movies'][rel] = dict(f, object=put_object(raw))
    used = set(e['object'] for a in nm2['archives'].values() for e in a['entries'] if 'object' in e) | \
           set(f['object'] for f in nm2['files'].values()) | set(f['object'] for f in nm2['dub_movies'].values())
    nm2['objects'] = {h: OBJ[h] for h in sorted(used)}
    json.dump(nm2, open(os.path.join(dst, 'data', 'manifest.json'), 'w'), indent=1)
    json.dump(tables, open(os.path.join(dst, 'translation', f'text_tables_{ed}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for f in ('textlib.py', 'apply_patch.py'): shutil.copyfile(os.path.join(os.path.dirname(os.path.abspath(__file__)), f), os.path.join(dst, f))
    print(ed, 'text', len(tables), 'objects', len(used), 'download', sum(OBJ[h]['size'] for h in used))
json.dump({h: OBJ[h] for h in sorted(OBJ)}, open(os.path.join(OUTA, 'objects.json'), 'w'), indent=1)
print('asset store objects', len(OBJ), 'bytes', sum(o['size'] for o in OBJ.values()))
