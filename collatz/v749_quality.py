"""Explicit applicability/geometry audit; never clip or replace legacy estimates."""
import json
from pathlib import Path
import numpy as np

def analyze(rows):
    duplicate={};bounds={}
    for r in rows:
        key=r['mode']+'/'+r['flux'];d=duplicate.setdefault(key,dict(full=0,full_duplicate=0,windows=0,window_duplicate=0))
        x=np.asarray(r['values'],float);d['full']+=1
        def dup(y):
            cloud=np.lib.stride_tricks.sliding_window_view(y,5)
            return len(np.unique(cloud,axis=0))<len(cloud)
        d['full_duplicate']+=dup(x)
        for i in range(0,len(x)-96+1,6):d['windows']+=1;d['window_duplicate']+=dup(x[i:i+96])
    for n,b in [('CorrelationD2',2),('GrassbergerProcaccia',4),('InformationD1',2),('LevinaBickel',2),('TwoNN',2),('PCA_Participation',3),('LocalPCA',5)]:
        x=[r['estimates'][n] for r in rows if r['estimates'][n] is not None];bounds[n]=dict(n=len(x),embedding_reference=b,above_reference=sum(v>b+1e-8 for v in x),maximum=max(x))
    return dict(duplicate_embedding=duplicate,dimension_diagnostics=bounds,scope='Finite sample estimates may exceed embedding reference; flag for interpretation, do not truncate or silently exclude. Duplicate delay vectors imply current DANCo adapter rejects the cloud. No backend run claimed.')
if __name__=='__main__':
    rows=[json.loads(l) for l in Path('results/v748_real_null.jsonl').read_text().splitlines()];Path('results/v749_quality.json').write_text(json.dumps(analyze(rows),indent=2)+'\n')
