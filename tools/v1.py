import sys;sys.path.insert(0,'tools')
import st,struct
def cmds(v,lim=400):
    a=0;R=[];ret=None
    for _ in range(3000):
        w=struct.unpack_from('>16H',v,a); c=w[0]
        if c&0x8000: break
        if not c&0x4000: R.append((a,c&15,w[2],w[3],w[4]*8,(w[5]>>8&63)*8,w[5]&255,struct.unpack('>8h',struct.pack('>8H',*w[6:14]))))
        j=c>>12&3
        if j==0:a+=32
        elif j==1:a=w[1]*8
        elif j==2: ret=a+32 if ret is None else ret;a=w[1]*8
        else: a=ret if ret is not None else a+32; ret=None
        if a>=0x80000:break
    return R
if __name__=='__main__':
    for n in sys.argv[1:]:
        S=st.load(f'work/st/{n}.state'); C=cmds(S['VDP1_VRAM']); print(n,len(C),{k:len(x) for k,x in S.items() if k not in('H','snap')})
        for c in C[:25]: print('  %05x t%d pm%04x col%04x adr%05x %dx%d %s'%c)
        for i,nm,o,z in S['H']: 
            if nm in('RawRegs',): print(nm,z)
        s=S['snap']; k=s.find(b'RawRegs')
        print('raw',k,s[k+7:k+11].hex(), ' '.join('%04x'%x for x in struct.unpack_from('<128H',s,k+11)))
