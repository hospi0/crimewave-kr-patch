"""바꾸는 파일의 원본 조각이 디스크 다른 자리에도 있는지"""
import sys,os;sys.path[:0]=['tools']
import disc
D=disc.Disc(); raw=open(disc.DIR+disc.T1,'rb').read(); u=b''.join(raw[i+16:i+2064] for i in range(0,len(raw),2352))
for f in os.listdir('work/new'):
    a=D.rd(f); b=open('work/new/'+f,'rb').read(); s=[i for i in range(len(a)) if a[i]!=b[i]]
    pts=[s[len(s)*k//6]&~15 for k in range(6)]; r=[]
    for p in pts:
        k=a[p:p+48]
        if len(set(k))<8: continue
        q=u.find(k);h=[]
        while q>=0: h.append((q//2048,q%2048));q=u.find(k,q+1)
        r.append(len(h))
    print(f,'LBA',D.F[f],'나온 횟수',r)
