# -*- coding: utf-8 -*-
"""trans/ko.tsv → work/new/{TEXT.BIN,Z0005,DATA.BIN}  (글꼴 Z0005 = JIS 목록 + 압축 16x16 1비트)
trans/charmap.txt: 음절 순서(= JIS 0x3021 부터). 첫 배포 뒤 고정."""
import sys,os,struct; sys.path[:0]=['tools']
import text as T, clz, sh2asm
from PIL import Image,ImageDraw,ImageFont
SYM={' ':0x2121,'。':0x2123,'.':0x2123,':':0x2127,'！':0x212A,'!':0x212A,'（':0x214A,'）':0x214B,'[':0x214E,']':0x214F}
def load(): return {int(a):t for a,t in (l.rstrip('\n').split('\t') for l in open('trans/ko.tsv',encoding='utf-8') if l.strip())}
def norm(t):
    for p in '。！：）':  t=t.replace(p+' ',p)
    return t.replace(': ',':')
def code(c,M):
    if c in SYM: return SYM[c]
    if c.isascii() and c.isalnum(): return 0x2300|ord(c)
    i=M.index(c); return (0x30+i//94)<<8|0x21+i%94
def glyph(c):
    im=Image.new('L',(16,16)); d=ImageDraw.Draw(im); d.fontmode='1'
    c={'。':'.','！':'!','（':'(','）':')'}.get(c,c)
    f=ImageFont.truetype('C:/claude/utils/font/Galmuri-v2.40.3/Galmuri14.ttf',15)
    l,t,r,b=f.getbbox(c,anchor='ls'); x=(16-(r-l)+1)//2-l
    if c=='.': x=2
    if c=='(': x=16-(r-l)-2-l
    if c==')': x=2-l
    y=14 if t>=-14 and b<=2 else 13
    assert y+t>=0 and y+b<=16 and x+l>=0 and x+r<=16,(c,l,t,r,b,x)   # 잘림 금지
    d.text((x,y),c,fill=255,font=f,anchor='ls')
    p=[v>127 for v in im.getdata()]; assert any(p),c
    return b''.join(struct.pack('>H',sum(p[y*16+x]<<(15-x) for x in range(16))) for y in range(16))
def main():
    K={i:norm(t) for i,t in load().items()}; d=bytearray(T.load()); o=bytes(d); rows=T.rows(o)
    p='trans/charmap.txt'; M=list(open(p,encoding='utf-8').read().strip()) if os.path.exists(p) else []
    M+=sorted({c for t in K.values() for c in t if '가'<=c<='힣'}-set(M)); open(p,'w',encoding='utf-8').write(''.join(M))
    used={c for t in K.values() for c in t}-{' '}; used|=set('0123456789[]:')
    IX=sorted({code(c,M):c for c in used}.items()); assert len(IX)<=234,len(IX)
    idx=b''.join(struct.pack('>H',a) for a,_ in IX); idx=idx.ljust(470,b'\xff')+b'\0\x09'
    bm=b''.join(glyph(c) for _,c in IX).ljust(7488,b'\0'); z=clz.enc(bm); assert clz.dec(z,7488)[0]==bm
    z+=b'\0\0\0\0'; z+=b'\0'*(-len(z)%4); assert len(z)//4<=0x5ab,len(z)
    z=z.ljust(0x5ab*4,b'\0'); os.makedirs('work/new',exist_ok=True)   # 크기표(DATA.BIN)를 안 건드리게 원래 길이로
    open('work/new/Z0005','wb').write(idx+z); assert len(idx+z)==6276
    # 문자열 묶음
    lo=min(r[5] for r in rows if r[5]); hi=max(r[5] for r in rows); hi+=len(T.cstr(o,hi))+1
    a=T.BASE+lo; e=T.BASE+hi; d[a:e]=bytes(e-a); q=a; pool={}; W=0
    for i,r in enumerate(rows):
        if not r[5]: assert i not in K,i; continue
        if i in K: b=b'\x1b$B'+b''.join(struct.pack('>H',code(c,M)) for c in K[i])+b'\x1b(J'
        else: b=T.cstr(o,r[5])
        if b not in pool: assert q+len(b)+1<=e; pool[b]=q-T.BASE; d[q:q+len(b)]=b; q+=len(b)+1
        struct.pack_into('>H',d,T.TBL+12*i+10,pool[b])
    print('글자',len(IX),'/ 234 · 문자열',len(pool),'남은 자리',e-q)
    # 줄바꿈·공백 폭 코드
    L=0x218000
    def put(ad,src,old,mx):
        c=sh2asm.assemble(src,ad); c=c[0] if isinstance(c,tuple) else c; c=c[:mx] if not any(c[mx:]) else c
        assert o[ad-L:ad-L+len(old)//2]==bytes.fromhex(old),hex(ad); assert len(c)<=mx,(hex(ad),len(c),mx); d[ad-L:ad-L+len(c)]=c; return len(c)
    put(0x2187F8,'add #-33,r1\nextu.b r1,r2\nmov #2,r1','71de621ce101',6)
    put(0x2187CE,'x:\nbt t\n'+'nop\n'*60+'t:\nnop','8947',999) if 0 else None
    d[0x2187CE-L:0x2187D0-L]=b'\x89'+bytes([(0x218848-0x2187D2)//2])
    d[0x218808-L:0x21880C-L]=struct.pack('>HH',0xA000|(0x21881E-0x21880C)//2,9)
    d[0x21881A-L:0x21881E-L]=struct.pack('>HH',0xA000|((0x2185C6-0x21881E)//2&0xfff),9)
    n=put(0x21881E,'''mov r8,r0
cmp/eq #0x21,r0
bf ls
mov.w @r6,r1
add #-16,r1
mov.w r1,@r6
ls:
mov.l @r15,r1
mov.l r1,@(16,r15)
mov.l @(4,r15),r1
mov.l r1,@(20,r15)
mov.l @(4,r6),r1
mov.l r1,@(24,r15)
mov.l @(8,r6),r1
mov.l r1,@(28,r15)
cmp/eq #0x21,r0
bf le
mov.w @r6,r1
add #8,r1
mov.w r1,@r6
le:
nop
nop''','8d02',42); assert n==42,n
    d[0x218844-L:0x218848-L]=struct.pack('>HH',0xA000|((0x2185C4-0x218848)//2&0xfff),0xE400)
    n=put(0x218848,'''mov r5,r1
add #-2,r1
mov.b @r1+,r0
cmp/eq #0x21,r0
bf no
mov.b @r1,r0
cmp/eq #0x21,r0
bf no
nop
nop
no:
nop''','AEBF'.lower() if 0 else o[0x218848-L:0x21884A-L].hex(),24)
    d[0x218858-L:0x218860-L]=struct.pack('>4H',0xA000|((0x2187DE-0x21885C)//2&0xfff),9,9,9)
    assert o[0x218C58-L:0x218C5E-L]==bytes.fromhex('d356a0251f39')
    d[0x218C58-L:0x218C5E-L]=struct.pack('>3H',0xA000|(0x218D46-0x218C5C)//2,0x7D08,9)
    assert len(d)==len(o); open('work/new/TEXT.BIN','wb').write(d)
if __name__=='__main__': sys.stdout.reconfigure(encoding='utf-8'); main()
