"""Arithmetic null: finite-bit uniform cylinders and exact geometric words.
Only valuations certified by the sampled bits are accepted. No Gaussian null replacement.
"""
from random import Random
from pathlib import Path
from collections import Counter
import argparse
import json, math
from .v716 import odd_step
from .v715 import cap,counts
from .v717 import cylinder_start
ROOT=Path(__file__).resolve().parents[1]

def observable_prefix(n, r, bits=None):
    """The longest valuation word certified by the supplied residue bits."""
    word = []
    bits_used = 1
    for _ in range(r):
        n, k = odd_step(n)
        if bits is not None and bits_used + k > bits:
            break
        bits_used += k
        word.append(k)
    return tuple(word)

def prefix(n, r, bits=None):
    """Return a complete word or None for callers requiring every step."""
    word = observable_prefix(n, r, bits)
    return word if len(word) == r else None

def geom_word(rng,r):
    word=[]
    for _ in range(r):
        k=1
        while rng.getrandbits(1)==0:k+=1
        word.append(k)
    return tuple(word)

def exhaustive(bits=13,r=4):
    hist=Counter(prefix(n,r,bits) for n in range(1,1<<bits,2));censored=hist.pop(None,0)
    for w,c in hist.items(): assert c==1<<(bits-1-sum(w))
    # Independent count of complete valuation words by total valuation sum.
    expected=sum(math.comb(k-1,r-1)*(1<<(bits-1-k)) for k in range(r,bits))
    assert sum(hist.values())==expected and expected+censored==1<<(bits-1)
    return dict(bits=bits,r=r,residues=1<<(bits-1),words=len(hist),certified=expected,censored=censored)

def historical_complete_case_run(paths=4096,r=128,bits=512,seed=721029):
    if paths<1 or r<1 or bits<2:raise ValueError('invalid experiment size')
    horizons=[h for h in (1,2,4,8,16,32,64,128) if h<=r]
    if r not in horizons:horizons.append(r)
    rows=[]; raw=[]
    for mode in ('uniform_residue','geometric_realized'):
        rng=Random(seed+(mode=='geometric_realized'));hist=Counter();surv=Counter();term=Counter();totals=[];censored=0
        for i in range(paths):
            if mode=='uniform_residue':
                n=rng.getrandbits(bits)|1;w=prefix(n,r,bits)
            else:
                w=geom_word(rng,r);n=cylinder_start(w,8);assert prefix(n,r)==w
            if w is None:censored+=1;continue
            hist.update(w);K=0;good=True
            for s,k in enumerate(w,1):
                K+=k;good &= K<=cap(s)
                if s in horizons:surv[s]+=good;term[s]+=K<=cap(s)
            totals.append(K);raw.append({'mode':mode,'path':i,'start':str(n),'word':list(w)})
        accepted=len(totals)
        rows.append({'mode':mode,'paths':paths,'accepted':accepted,'censored':censored,'mean_valuation':sum(totals)/(accepted*r) if accepted else None,'valuation_histogram':dict(sorted(hist.items())), 'horizons':[{'r':h,'prefix_hits':surv[h],'terminal_hits':term[h],'exact_prefix_probability':counts(h)['prefix_probability'],'exact_terminal_probability':counts(h)['terminal_probability']} for h in horizons]})
    return {'version':'7.21.0','seed':seed,'r':r,'bits':bits,'exhaustive':exhaustive(),'results':rows,'scope':'IID geometric law is exact on uniform 2-adic odd residues; finite sample censored if bit budget exhausted. Not a law for arbitrary positive-integer orbits, nor a convergence proof.'},raw

def record(mode, index, start, word, horizon):
    return dict(mode=mode, path=index, start=str(start), word=list(word),
                bits_used=1 + sum(word), first_censored_step=len(word) + 1 if len(word) < horizon else None)


def summarize_observed(records, horizons):
    attempted = len(records)
    histogram = Counter(k for row in records for k in row["word"])
    steps = sum(histogram.values())
    eligible = Counter()
    survived = Counter()
    terminal = Counter()
    first_one = complete_first_one = complete = 0
    for row in records:
        # k1 == 1 is known from the low two bits even when k1 itself is censored.
        is_one = int(row["start"]) % 4 == 3
        first_one += is_one
        if row["first_censored_step"] is None:
            complete += 1
            complete_first_one += is_one
        total, good = 0, True
        for h, k in enumerate(row["word"], 1):
            total += k
            below = total <= cap(h)
            good = good and below
            if h in horizons:
                eligible[h] += 1
                survived[h] += good
                terminal[h] += below
    table = []
    for h in sorted(horizons):
        exact = counts(h)
        table.append(dict(r=h, observed=eligible[h], censored=attempted - eligible[h],
                          prefix_hits=survived[h], terminal_hits=terminal[h],
                          exact_prefix_probability=exact["prefix_probability"],
                          exact_terminal_probability=exact["terminal_probability"]))
    return dict(paths=attempted, accepted=complete, censored=attempted - complete,
                observed_steps=steps, mean_valuation=sum(k * n for k, n in histogram.items()) / steps if steps else None,
                valuation_histogram=dict(sorted(histogram.items())), horizons=table,
                first_valuation_one=dict(hits=first_one, known=attempted,
                                         among_complete_hits=complete_first_one, among_complete_known=complete))


def run(paths=4096, r=128, bits=512, seed=721029):
    if paths < 1 or r < 1 or bits < 2:
        raise ValueError("invalid experiment size")
    horizons = {h for h in (1, 2, 4, 8, 16, 32, 64, 128, r) if h <= r}
    summaries, raw = [], []
    for mode in ("uniform_residue", "geometric_realized"):
        rng = Random(seed + (mode == "geometric_realized"))
        records = []
        for index in range(paths):
            if mode == "uniform_residue":
                start = rng.getrandbits(bits) | 1
                word = observable_prefix(start, r, bits)
            else:
                word = geom_word(rng, r)
                start = cylinder_start(word, 8)
                assert prefix(start, r) == word
            records.append(record(mode, index, start, word, r))
        summaries.append(dict(mode=mode, **summarize_observed(records, horizons)))
        raw.extend(records)
    return dict(version="7.60", seed=seed, r=r, bits=bits, results=summaries,
                scope="Hits use observed words at each horizon. Exact probabilities are unconditional. "
                      "The low-two-bit first-valuation event is known for every attempted start."), raw


def censor_oracle():
    rows = [record("uniform_residue", i, n, observable_prefix(n, 5, 8), 5)
            for i, n in enumerate(range(1, 256, 2))]
    return summarize_observed(rows, set(range(1, 6)))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--legacy", action="store_true", help="reproduce the frozen v7.21 files")
    cli.add_argument("--output", type=Path, help="directory for the summary and every attempted path")
    args = cli.parse_args()
    summary, records = historical_complete_case_run() if args.legacy else run()
    directory = args.output or (ROOT / "results" if args.legacy else None)
    if directory is not None:
        directory.mkdir(parents=True, exist_ok=True)
        stem = "v721" if args.legacy else "v760_prefix"
        (directory / (stem + ".json")).write_text(json.dumps(summary, indent=2) + "\n")
        with (directory / (stem + "_paths.jsonl")).open("w") as out:
            for row in records:
                out.write(json.dumps(row, separators=(",", ":")) + "\n")
    print(json.dumps(summary, indent=2))
