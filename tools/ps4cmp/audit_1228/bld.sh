. /tmp/w/env.sh; export DQH_WORK=$1 DQH_FSCALE=$2; T=/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools; set -e
bash $T/namefmt/mk.sh /tmp/namefmt | tail -1; bash /tmp/w/kb/mk.sh | tail -1; cd /tmp/w/port; bash mk.sh >/dev/null; python3 -B build17.py | tail -2; cp internal_36.ips $3; sha256sum $3
