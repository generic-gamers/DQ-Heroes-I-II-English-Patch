import subprocess
O='/mnt/user-data/outputs/eden_tmp/'
src=open('port22.c').read(); b=open('b22.py').read()
def cut(s,a,z):
    i=s.index('\n# %d '%a)+1; j=s.index('\n# %d '%z,i)+1; return s[:i]+s[j:]
order=[1,2,3,4,5,6,7,8,9,10,11,12,15,16,17,14]
def without(s,*st):
    for x in st: s=cut(s,x,order[order.index(x)+1])
    return s
def var(n,c=lambda s:s,bb=lambda s:s):
    t=c(src); u=bb(b); assert t!=src or u!=b,n
    open('port.c','w').write(t); open('bv.py','w').write(u); subprocess.check_call(['bash','mk.sh'],stdout=subprocess.DEVNULL)
    print(n,subprocess.check_output(['python3','bv.py']).decode().split('\n')[0]); open(O+'v_'+n+'.ips','wb').write(open('cur.ips','rb').read())
