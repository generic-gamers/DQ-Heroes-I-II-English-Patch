#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Merge the split release zips of one edition into the single GitHub release zip.

  python merge_release_parts.py PARTS_FOLDER Undub|Dub [OUTPUT_FOLDER]

PARTS_FOLDER holds DQH_English_<Edition>_v<version>_part1.zip, _part2.zip, ... (what package_release.py wrote
before the release became one zip per edition). The result is DQH_English_<Edition>.zip in OUTPUT_FOLDER
(default: PARTS_FOLDER), with the same files and folder layout. Python 3.8+, standard library only.
"""
import sys, os, re, glob, zipfile
def main():
    if len(sys.argv) < 3 or sys.argv[2] not in ('Undub', 'Dub'): sys.exit(__doc__)
    src, ed = sys.argv[1], sys.argv[2]
    out = sys.argv[3] if len(sys.argv) > 3 else src
    parts = sorted(glob.glob(os.path.join(src, f'DQH_English_{ed}_v*_part*.zip')), key=lambda p: int(re.search(r'_part(\d+)\.zip$', p).group(1)))
    if not parts: sys.exit('no parts found for ' + ed)
    ver = {re.search(r'_v([\d.]+)_part', p).group(1) for p in parts}
    if len(ver) != 1: sys.exit('parts of more than one version: ' + ', '.join(sorted(ver)))
    nums = [int(re.search(r'_part(\d+)\.zip$', p).group(1)) for p in parts]
    if nums != list(range(1, len(nums) + 1)): sys.exit('missing part(s): found ' + str(nums))
    os.makedirs(out, exist_ok=True)
    dst = os.path.join(out, f'DQH_English_{ed}.zip')
    seen = set()
    with zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED, compresslevel=1, allowZip64=True) as z:
        for p in parts:
            with zipfile.ZipFile(p) as pz:
                for info in pz.infolist():
                    if info.filename in seen: sys.exit('duplicate file in parts: ' + info.filename)
                    seen.add(info.filename)
                    with pz.open(info) as fi, z.open(zipfile.ZipInfo(info.filename, info.date_time), 'w', force_zip64=True) as fo:
                        while True:
                            b = fi.read(1 << 20)
                            if not b: break
                            fo.write(b)
            print('merged', os.path.basename(p))
    print(f'wrote {dst} ({os.path.getsize(dst)/2**20:.0f} MiB, {len(seen)} files)')
main()
