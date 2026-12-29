import capstone,struct
d=open('/tmp/w/pt/main_upd.bin','rb').read()
cs=capstone.Cs(capstone.CS_ARCH_ARM64,capstone.CS_MODE_ARM)
def dis(a,n):
    return [f"{i.address:x}: {i.mnemonic} {i.op_str}" for i in cs.disasm(d[a:a+n],a)]
