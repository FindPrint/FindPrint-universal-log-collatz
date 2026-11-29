"""Regenerate v7.14–v7.17 artifacts in place."""
import json
from pathlib import Path
from .v714 import certify
from .v715 import counts
from .v716 import solve,brute
from .v717 import run
OUT=Path(__file__).resolve().parents[1]/'results'
def save(name,obj): (OUT/name).write_text(json.dumps(obj,indent=2)+('\n' if name=='v714.json' else ''))
def main():
    save('v714.json',certify());save('v715.json',[counts(r) for r in [1,2,5,10,20,50,100,200,500]])
    rows=[]
    for j in [16,17,18,19,20,22,24]:
        a=solve(j);a['brute_checked']=j<=19
        if j<=19:
            b=brute(j,a['r']);assert b==[x['surviving_integers'] for x in a['stats']];a['brute_counts']=b
        rows.append(a)
    save('v716.json',rows);save('v717.json',run())
if __name__=='__main__': main()
