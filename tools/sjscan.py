import sys,re,glob,os
R=re.compile(rb'(?:[\x81-\x84\x88-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]|[\x20-\x7e\n]){2,}')
J=re.compile(rb'(?:\x82[\x9f-\xf1]|\x83[\x40-\x96]|[\x88-\x97][\x40-\xfc])')
def ok(b):
    try:s=b.decode('cp932')
    except:return None
    k=sum('぀'<=c<='ヿ' for c in s); return s if k>=2 and k*3>=len(s.strip()) or k>=3 else None
for f in sys.argv[1:]:
    d=open(f,'rb').read(); n=0
    for m in R.finditer(d):
        s=ok(m[0]); s=s if s and len(set(s))>=5 else None
        if s: n+=1; print(os.path.basename(f),hex(m.start()),repr(s)) if n<=400 else 0
