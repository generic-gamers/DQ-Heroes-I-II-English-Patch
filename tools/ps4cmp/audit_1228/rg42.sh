. /tmp/w/env.sh; T=/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools; export DQH_WORK=/tmp/w/trial_fs100 DQH_FSCALE=1.0 PYTHONPATH=/tmp/w/port:$T/ps4cmp:/tmp/w
cd /tmp/w/port
for t in d1hero38 d1lim d1lim7 d1acc d2acc d1win36 d1cry kbwin kbmove d2bal d2todo d2plate d2e38 d2online d2fit d2five d2nobreak; do echo "=== $t"; timeout 1500 python3 -B $( [ -f $t.py ] && echo $t.py || echo $T/ps4cmp/$t.py ) 2>&1 | grep -v "^text 0x" | tail -5; done
echo "=== codecheck"; timeout 900 python3 -B codecheck.py internal_42f100.ips 2>&1 | tail -3; echo "=== chkreloc"; timeout 900 python3 -B chkreloc.py 2>&1 | tail -2
echo "=== namefmt"; cd $T/namefmt; timeout 3000 python3 -B test_namefmt.py /tmp/w/trial_fs100/build /tmp/namefmt full 2>&1 | tail -4
echo ALLDONE
