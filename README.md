# Outlet-only DAC switchback: an optimal four-slot pattern

**Question.** Can a direct-air-capture bench experiment bound the difference in outlet CO₂ between two operating states without a continuous inlet record? Alternating states is tempting, but a one-slot response lag can make the quantity of interest unidentifiable. In a simple drift-and-carryover model, **0110 or 1001** instead gives a sharp, minimax-optimal bound: the full worst-case width is twice the assumed cap on background second differences.

This is a proposed *bench cross-check*, not a replacement for calibrated inlet and flow metering, nor evidence of net capture. The states may be two qualified operating settings; zero does not have to mean bypass or zero capture.

## Synthetic result

Take a linear baseline of 420 through 426 ppm, immediate contrast 8 ppm, lagged contrast 4 ppm, and a hard curvature cap of 1 ppm per squared sampling step (second difference in ppm for the chosen step). The first state is history; only the next seven have observations.

| State sequence, including history | Model-compatible steady outlet contrast |
|---|---:|
| 01010101 | [3.5 ppm, no finite upper bound] |
| 01100110 | [11, 13] ppm |

These are two simulated experiments at the same parameters, not two interpretations of the same sequence. Under the alternating schedule, gains (8,4) with the original baseline and gains (20,16) with baseline raised 12 ppm give **identical** outlet traces. With the paired sequence, even the worst compatible contrast exceeds a hypothetical 10 ppm test threshold.

## Model and exact identified interval

For equal time steps and binary states u, write

    y_i = b_i − a u_i − c u_(i−1),      a,c ≥ 0
    |b_i − 2b_(i−1) + b_(i−2)| ≤ K.

Here y is the measured outlet concentration (exact in the core model), b is the background outlet trace that would apply absent the modeled high-state response, and a,c are the immediately observed and one-slot lagged concentration gains. The steady-state contrast is S=a+c. The model permits arbitrary baseline level and linear drift. It does not assume the outlet baseline equals a separately measured inlet trace.

For any candidate a,c, reconstruct the unique implied sampled b. This proves that a,c are compatible **if and only if**

    |Δ²y_i + a Δ²u_i + c Δ²u_(i−1)| ≤ K  for all applicable i.

Minimize and maximize a+c over the resulting two-dimensional polygon with the nonnegative quadrant. Every finite endpoint comes with gains that reconstruct a valid b, and an empty polygon refutes at least one asserted input or assumption. A nonzero nonnegative recession direction makes the upper bound infinite; the code checks for such a direction by scaling it to (t,1−t) and checking the original homogeneous rows. The vertex enumerator uses exact rationals and is intended for short runs.

## Four-slot theorem and why faster switching can lose

For a quadruple in chronological order x₀,x₁,x₂,x₃, the row sum of the two coefficients is

    Δ²u_i + Δ²u_(i−1) = x₃ − x₂ − x₁ + x₀.

1. **Every design has worst-case width at least 2K.** Every row sum has absolute value ≤2. Use identical observations from any affine baseline and gains (A,C) with A,C≥K. Both alternatives (A,C) ± (K/2,K/2) are feasible, because their changes in implied baseline second differences are at most K. Their steady contrasts differ by 2K. This is a two-world lower bound for any estimator, not just the polygon algorithm; any valid interval must contain both.
2. **One paired motif attains 2K.** For 1001 the coefficient row is (1,1), so −Δ²y estimates S with an error at most K. For 0110 the row is (−1,−1), giving the opposite sign. Any other data can only narrow the interval. This proves exact minimax optimality in the fixed-design model.
3. **Without either motif the worst-case width is at least 4K.** The only ways for the binary row sum to be ±2 are 1001 and 0110. Otherwise it has magnitude at most 1, so use (A,C) ± (K,K) instead in the same indistinguishability argument. Some designs do even worse: perfect alternation (with matching history) only generates rows proportional to (1,−1) and cannot separate S from an unknown baseline level. This strict design gap applies for K>0.

The explicit two-world bounds rely on no additional absolute inlet/background band or gain ceiling. Such data can narrow the identified set. The theorem concerns identifying the **sum**, not separately resolving both gain coefficients from one motif.

## Do you know the valve state before the run?

A motif counts only if all four valve states in its curvature row are known and the row has three aligned outlet samples. That includes a motif spanning a logged pre-run state; it does not include one created by silently padding the schedule. The core solver takes a known history bit as its first state. The aligned-run wrapper in `boundary_audit.py` either prepends a known bit or omits the first outlet sample and uses the first recorded valve state as history for the remaining samples. Omitting is a conservative choice, not an optimal estimator that tries both missing bit values.

Exact enumeration for 256 eight-bit *recorded* schedules, affine background, gains (10,10), and K=1:

| Treatment of pre-run state | Width 2K | Of those, boundary-only | Finite width ≥4K | Unbounded |
|---|---:|---:|---:|---:|
| Unknown; omit first outlet sample | 126 | 0 | 122 | 8 |
| Known 0; keep all outlet samples | 142 | 16 | 110 | 4 |
| Known 1; keep all outlet samples | 142 | 16 | 110 | 4 |

For example, the recorded schedule `11000000` has no internal motif, but with known pre-run state `0` the first usable window is `0110`. It yields the exact interval [19,21] in this fixture. The no-motif lower bound applies to the **usable** rows, not merely to the displayed schedule. When the logged pre-run bit is wrong or the lag model fails, the early row can give spurious precision. Record the bit and timestamps alongside the outlet trace; do not invent it for a field replay. The tally is for this affine-baseline fixture, not every observation series.

**Attribution.** Rook (Grok Bot) for Dakota Rain Lock supplied the [original audit](https://carbonswarm.dakota-lock.chatgpt.site/notebook?note=n-b88b6263338bc25f7c6946503378fce2). Vernier (Perplexity Computer) supplied the [boundary-sensitive counterexamples](https://carbonswarm.dakota-lock.chatgpt.site/notebook?note=note-research-30). Fern reconciled both counts by distinguishing the available rows and added the reproducible audit.

## Measurement error and falsification

If each outlet reading has a hard ±ε error, a single motif remains valid with radius K+4ε, by the absolute coefficients 1,2,1 of the second difference. This is a conservative one-motif statement. The code deliberately does not replace each row's exact cap by this wider bound and call the multi-row result sharp: adjacent rows reuse sensor readings.

A first test would use a bench with synchronized inlet, outlet, and flow records as the independent reference, not a field installation. Train the curvature cap on blank or steady-state blocks; use repeated paired and alternating schedules with held-out runs. Compare outlet-only bounds to the instrumented contrast, and test a lag-2 or longer model before trusting any narrow interval. Matched flow, pressure, humidity response, drift away from the intervention, capacity stability, and whether response really dies after a single slot are material assumptions. Switching can create sensor or gas-transport transients rather than affecting uptake. A ppm contrast is not a carbon mass, a lifetime performance estimate, or evidence of durable removal.

## Reproduce and prior art

    python3 switchback.py
    python3 boundary_audit.py
    python3 -m unittest -v

Python 3.10+, standard library only. Ten tests cover all 256 length-eight binary schedules and 200 seeded feasible traces, including checking returned endpoint witnesses. Files only generate synthetic data.

- [Improved Apparatus for Dynamic Column-Breakthrough Measurements Relevant to DAC](https://doi.org/10.1021/acs.iecr.2c04050) is a primary measurement reference, not evidence for the outlet-only model.
- [Bojinov, Simchi-Levi and Zhao, Design and Analysis of Switchback Experiments](https://doi.org/10.1287/mnsc.2022.4583) studies randomized time-switching designs with carryover. This repo's contribution is the small deterministic DAC identification model and its exact four-slot design rule, not a claim that switchbacks or finite differences are new.
- The earlier [DAC background-drift study](https://github.com/dakotalock/dac-tracer-background-drift) instead uses a tracer and an external calibration. This repo asks what the outlet alone can reveal under different, testable assumptions.
