# -*- coding: utf-8 -*-
"""게임의 문단 그리기 함수(0x218DCC)를 스테이트 메모리 위에서 SH-2 흉내로 실행 → 그림
python tools/simdraw.py jp|kr 폭 출력.png 행번호..."""
import sys,struct; sys.path[:0]=['tools']
import st,sh2sim,text as T,clz
from PIL import Image
class Sim:
    def __init__(s,kr):
        S=st.load('work/st/4.state'); L=bytearray(S['WorkRAML']); H=bytearray(S['WorkRAMH'])
        t=open('work/new/TEXT.BIN' if kr else 'work/disc/TEXT.BIN','rb').read(); z=open('work/new/Z0005' if kr else 'work/disc/Z0005','rb').read()
        L[0x18000:0x18000+len(t)]=t; s.t=t
        s.m=sh2sim.Mem(); s.m.map(0x200000,L); s.m.map(0x6000000,H); s.m.map(0x5000000,z[:0x1d8]+clz.dec(z[0x1d8:],7488)[0]); s.m.map(0x7000000,bytes(0x80000)); s.m.map(0x4000000,bytes(0x10000))
    def draw(s,b,w,flag=0xC1010100,h=240,P=512):
        m=s.m; m.regions[-1][1][:]=bytes(0x10000); m.regions[-2][1][:]=b'\xf5'*0x80000
        m.regions[-1][1][0x100:0x100+len(b)+1]=b+b'\0'
        struct.pack_into('>II',m.regions[-1][1],0x40,0x6004000,flag)
        sp=0x400E000; m.w32(sp,0x4000040)
        c=sh2sim.CPU(m,0x218DCC,{4:0x4000100,5:w,6:0x7000000+P*8+16,7:P},sp); c.pr=0xDEAD0000
        n=0
        while c.pc!=0xDEAD0000:
            if c.pc==0x29190C:
                a=c.r[4]; c.r[0]=0x5000000 if a==0x60051A4 else 0x50001D8 if a==0x60051C4 else m.r32(a+8) or m.r32(a+16); c.pc=c.pr; continue
            if c.pc==0x290A8C: c.pc=c.pr; continue
            c.step(); n+=1; assert n<9_000_000
        return Image.frombytes('L',(P,h),bytes(m.regions[-2][1][:P*h])).point(lambda v:{0xf5:40,3:255,0x88:0}.get(v,150))
if __name__=='__main__':
    s=Sim(sys.argv[1]=='kr'); rows=T.rows(s.t); w=int(sys.argv[2]); ids=[int(x) for x in sys.argv[4:]]
    O=Image.new('L',(512*2,0)); L=[]
    for i in ids: L.append(s.draw(T.cstr(s.t,rows[i][5]),w).crop((0,0,w+40,120)))
    W=w+44; C=max(1,1500//W); im=Image.new('L',(W*C,122*((len(L)+C-1)//C)),90)
    for k,g in enumerate(L): im.paste(g,(k%C*W,k//C*122))
    im.save(sys.argv[3])
