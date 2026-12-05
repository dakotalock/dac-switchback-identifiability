"""Replay the length-eight switchback audit under explicit history conventions."""

from fractions import Fraction
from itertools import product

from switchback import bounds, outlet

MOTIFS = ((0, 1, 1, 0), (1, 0, 0, 1))


def has_motif(states):
    """Check only the supplied valve states, including any supplied history."""
    states = tuple(states)
    return any(states[i:i + 4] in MOTIFS for i in range(len(states) - 3))


def run_bounds(states, observed, cap, *, pre_run=None):
    """Analyze an aligned run: one outlet observation per recorded valve state.

    With a known pre-run bit, use every observation. Otherwise leave the first
    observation out of the analysis, so no constraint depends on unknown
    history. This conservative choice is not a union over unknown histories.
    """
    states, observed = tuple(states), tuple(observed)
    if len(states) != len(observed):
        raise ValueError("Need one outlet observation per recorded valve state")
    if pre_run is None:
        return bounds(states, observed[1:], cap)
    return bounds((pre_run,) + states, observed, cap)


def replay(pre_run=None):
    """Exact counts for K=1, gains (10,10), and an affine outlet background."""
    if pre_run is not None and (type(pre_run) is not int or pre_run not in (0, 1)):
        raise ValueError("Specify no pre-run state, 0, or 1")
    result = {"width_2": 0, "boundary_only": 0, "unbounded": 0, "finite_at_least_4": 0}
    for states in product(range(2), repeat=8):
        history = (0 if pre_run is None else pre_run,)
        observed = outlet(history + states, range(420, 428), 10, 10)
        usable = states if pre_run is None else history + states
        interval = run_bounds(states, observed, 1, pre_run=pre_run)
        width = None if interval.high is None else interval.high - interval.low
        if has_motif(usable):
            if width != Fraction(2):
                raise AssertionError(f"Motif case did not give width 2: {usable}")
            result["width_2"] += 1
            result["boundary_only"] += not has_motif(states)
        elif width is None:
            result["unbounded"] += 1
        elif width >= 4:
            result["finite_at_least_4"] += 1
        else:
            raise AssertionError(f"Non-motif case had width below 4: {usable}")
    return result


if __name__ == "__main__":
    print("Pre-run history      Width 2   Boundary-only¹   Finite ≥4   Unbounded")
    for pre_run in (None, 0, 1):
        r = replay(pre_run)
        label = "unknown / omit" if pre_run is None else f"known {pre_run}"
        print(f"{label:19} {r['width_2']:7} {r['boundary_only']:16}"
              f" {r['finite_at_least_4']:11} {r['unbounded']:11}")
    print("¹ Subset of Width 2.")
