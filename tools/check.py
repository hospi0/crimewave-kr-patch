import sys,struct;sys.path[:0]=['tools']
import text as T,build_text as B
o=T.load(); n=open('work/new/TEXT.BIN','rb').read(); rows=T.rows(o); nr=T.rows(n); K=B.load(); M=list(open('trans/charmap.txt',encoding='utf-8').read())
ix=lambda f:[x for x in struct.unpack('>235H',open(f,'rb').read()[:470]) if x!=0xffff]
A=ix('work/disc/Z0005');Z=ix('work/new/Z0005'); assert Z==sorted(set(Z))
print('원래 글꼴 부호·영숫자 중 빠진 것',[bytes([0x1b,0x24,0x42,x>>8,x&255]).decode('iso2022_jp') for x in A if x<0x2400 and x not in Z])
def codes(b):
    r=[];i=0;k=0
    while i<len(b):
        if b[i]==27: k=b[i+1]==0x24;i+=3;continue
        if k: r.append(b[i]<<8|b[i+1]);i+=2
        else: r.append(0x2300|b[i]);i+=1
    return r
bad=0
for i,(r,s) in enumerate(zip(rows,nr)):
    assert r[:5]==s[:5]
    if not r[5]: continue
    a=T.cstr(o,r[5]);b=T.cstr(n,s[5])
    if i not in K: print('그대로',i,a[:60]); assert a==b; continue
    c=codes(b)
    if [x for x in c if x!=0x2121 and x not in Z] or c!=[B.code(x,M) for x in B.norm(K[i])]: bad+=1;print('오류',i)
    wa=len(codes(a))*16 if 27 in a else len(a)*8; wb=sum(8 if x==0x2121 else 16 for x in c)
    if wb>wa and wb>112 and i not in(16,17,18,19,20,24): print('넓음',i,wa,wb,K[i],'|',T.cstr(o,r[0]).decode('latin1'))
d=[i for i in range(len(o)) if o[i]!=n[i]]; print('오류',bad,'바뀐 곳', {('코드' if i<0x577c0 else '글') for i in d},'코드 범위',hex(min(d)),hex(max(i for i in d if i<0x577c0)),'글 끝',hex(max(d)))
