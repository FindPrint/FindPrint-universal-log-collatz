# v7.60 bit-budget pilot protocol

This protocol fixes the design before generating the new orbits. The published v7.48 sample was used to identify the bit boundary. Its starts are excluded from both new cohorts.

## Population and controls

Use two independent cohorts of eight uniform odd 1,024-bit integer starts. Number paired units from zero in each cohort. Use Python's `random.Random` with seed `760029 + 100000 * cohort + 100 * unit` for the starting integer, seed plus one for IID geometric valuations, and seed plus two for the secondary permutations. Set the leading and trailing bits of each sampled start. For a geometric valuation, begin at one and add one for each successive zero bit before the first one. The shared starting size matches the log-size control within a pair. Valuations in that control are generated independently of the integer.

For each model, stop the initial prefix at its own first step $\tau$ satisfying $1+\sum_{i=1}^{\tau} k_i\ge1024$. Keep the crossing step in the raw trajectory. Compare the 234 steps immediately before the crossing with the 234 immediately after it, excluding the crossing from both segments. Keep an undersized segment with its observed length and status. Record a visit to the fixed point and keep its subsequent steps. Apply the same boundary and window rules to both models.

## Measurements

The principal flux is the odd-step valuation. Also retain log-size after each step. For the geometric reference use the exact positive dyadic recursion $x_{i+1}=(3x_i+1)/2^{k_{i+1}}$ from the paired starting size. Record its status as a synthetic reference. Original words and starts allow exact reconstruction. Preserve each segment's raw observations, normalize within that segment for the estimators and map a constant segment to zeros. Do not use the resulting retrospective segments as predictors.

Calculate the 29 historical slots directly on each segment and in chronological windows of length 96, stride 6 (24 windows on a full segment). Apply the four original noise diagnostics to each slot's rolling sequence on every arithmetic or geometric path. Retain all locations, zeros, constants, unavailable estimates, historical diagnostics and strict statuses. Opt into the published real DANCo adapter for this run and report its per-evaluation statuses. DANCo remains optional for other runs. Use replicate-specific diagnostic seeds, recorded in the output; select no estimators after examining the results.

## Primary effect and uncertainty

The single primary endpoint is the full-segment `Autocorr1` estimate of the valuations. For each pair compute the arithmetic post-minus-pre change minus the geometric post-minus-pre change. Report the mean of these paired differences, each cohort mean, the individual differences, and a 95% percentile interval using 10,000 resamples of complete pairs within each cohort (NumPy seed 760060). Record all denominators and missing endpoints; a cohort with no valid pairs makes the pooled estimate unavailable. The other 28 slots, four diagnostics and secondary flux are descriptive. The study does not test a descent prediction.

For each arithmetic trajectory, shuffle the complete prefix 32 times separately at horizons 234, $\tau$, and $\tau+96$, using seed plus two reset at each horizon. Count exactly which residue classes intersect the original 1,024-bit interval. Record every attempted permutation's feasibility and the corresponding counts. An empty set of feasible controls leaves a realized contrast unavailable. The geometric comparison above remains defined independently of that secondary check.
