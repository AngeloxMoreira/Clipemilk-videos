import sys, json, numpy as np
from numpy.lib.stride_tricks import sliding_window_view as sw
db = np.load(sys.argv[1]); n=int(sys.argv[2]) if len(sys.argv)>2 else 40
valid = db > -60
d = np.where(valid, db, np.nan)
k=300; pad=np.pad(d,(k//2,k//2),mode="edge")
base=np.nanmedian(sw(pad,k)[:len(db)],axis=1)
sp=np.nan_to_num(d-base, nan=-99)
sm=np.max(sw(np.pad(sp,(1,1),mode="edge"),3),axis=1)
picked=[]
for i in np.argsort(-sm):
    if all(abs(i-p)>90 for p,_ in picked): picked.append((int(i),float(sm[i])))
    if len(picked)>=n: break
json.dump(picked, open(sys.argv[1]+".p2.json","w"))
for i,v in sorted(picked, key=lambda x:-x[1])[:n]: print(f"{i//3600}:{i%3600//60:02d}:{i%60:02d} {v:+.1f}")
