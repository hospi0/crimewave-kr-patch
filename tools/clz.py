# -*- coding: utf-8 -*-
"""크라임 웨이브 자원 압축: n&0x80 = 그대로 (n&0x7f)개 / n=1~7F: 다음 값 n번 / 0: 길이 u8, 절대 위치 u16 복사"""
def dec(c,size):
    o=bytearray();i=0
    while len(o)<size:
        n=c[i]
        if n&0x80: m=n&0x7f;o+=c[i+1:i+1+m];i+=1+m
        elif n: o+=bytes([c[i+1]])*n;i+=2
        else:
            m=c[i+1];p=c[i+2]<<8|c[i+3]
            for k in range(m):o.append(o[p+k])
            i+=4
    return bytes(o),i
def enc(u):
    o=bytearray();lit=bytearray();i=0
    def fl():
        nonlocal lit
        while lit: k=lit[:127]; o.append(0x80|len(k)); o.extend(k); lit=lit[127:]
    while i<len(u):
        r=1
        while r<127 and i+r<len(u) and u[i+r]==u[i]: r+=1
        bl=0;bp=0
        for L in range(min(255,len(u)-i),4,-1):
            pass
            p=u.find(u[i:i+L],0,min(i,65535)) if L in(5,) or bl else -1
            if L==5 and p>=0: bl=5;bp=p
        if bl:   # 늘리기
            p=u.find(u[i:i+5],0,i)
            while p>=0 and p<i:
                k=5
                while k<255 and i+k<len(u) and p+k<i and u[p+k]==u[i+k]: k+=1
                if k>bl or bp==p: bl=max(bl,k);bp=p if k>=bl else bp
                p=u.find(u[i:i+5],p+1,i)
        if r>=3 and r>=bl-2: fl(); o+=bytes([r,u[i]]); i+=r
        elif bl>=5: fl(); assert u[bp:bp+bl]==u[i:i+bl]; o+=bytes([0,bl,bp>>8,bp&255]); i+=bl
        else: lit.append(u[i]); i+=1
    fl(); return bytes(o)
if __name__=='__main__':
    c=open('work/disc/Z0005','rb').read()[0x1d8:]; u=open('work/font_u.bin','rb').read()
    d,n=dec(c,len(u)); print(d==u,n,len(c),c[n:].hex()); e=enc(u); print(len(e),dec(e,len(u))[0]==u)
