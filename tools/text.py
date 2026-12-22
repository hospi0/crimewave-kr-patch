# -*- coding: utf-8 -*-
"""크라임 웨이브 문자열: TEXT.BIN 0x577C0 바탕 + 위치표 0x5C3FC (행=6칸 u16: 영 불 독 서 이 일)"""
import struct
BASE=0x577C0; TBL=0x5C3FC; COL=5
def load(): return open('work/disc/TEXT.BIN','rb').read()
def rows(d):
    # 첫 행은 표 바로 앞 4바이트 뒤부터: 행0 = 0002 0cc2 266d 1973 31e4 3d7d
    R=[];a=TBL
    while True:
        r=struct.unpack_from('>6H',d,a)
        if R and (r[0]<=R[-1][0]) : break
        R.append(r);a+=12
    return R
def cstr(d,o):
    e=d.index(b'\0',BASE+o); return d[BASE+o:e]
def dec(b):
    out='';i=0;k=False
    while i<len(b):
        if b[i:i+3]==b'\x1b$B': k=True;i+=3
        elif b[i:i+3]==b'\x1b(J': k=False;i+=3
        elif k: out+=(b'\x1b$B'+b[i:i+2]+b'\x1b(J').decode('iso2022_jp','replace');i+=2
        else: out+=bytes([b[i]]).decode('latin1');i+=1
    return out
if __name__=='__main__':
    d=load();R=rows(d);print(len(R),hex(TBL+12*len(R)))
    for i,r in enumerate(R): print(i,'%04x'%r[5],repr(cstr(d,r[0]).decode('latin1')),'|',dec(cstr(d,r[5])) if r[5] else '-',sep='\t')
