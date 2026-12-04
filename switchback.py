"""Exact identified set for a binary switchback with one-slot carryover."""
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import combinations


@dataclass(frozen=True)
class Bound:
    low: Q
    high: Q | None  # None means unbounded under the modeled assumptions.
    low_gains: tuple[Q, Q]
    high_gains: tuple[Q, Q] | None


def exact(value):
    if not isinstance(value, (str, int, Q)) or isinstance(value, bool):
        raise TypeError("Use integer, rational string, or Fraction")
    return Q(value)


def rows(states):
    """First state is known history; output observations begin at state 1."""
    if len(states) < 4 or any(type(u) is not int or u not in (0, 1) for u in states):
        raise ValueError("At least four binary states including one history bit are required")
    return [(d-2*c+b, c-2*b+a) for a,b,c,d in zip(
        states, states[1:], states[2:], states[3:])]


def bounds(states, observed, cap):
    """Exact steady contrast interval given exact outlet values and curvature cap."""
    r, y, k = rows(states), tuple(map(exact, observed)), exact(cap)
    if len(y) != len(states)-1 or k < 0:
        raise ValueError("Need one observation per state after history and a nonnegative cap")
    # Planes x*a+z*c <= b; gains a,c are nonnegative.
    planes = {(-1,0,Q(0)), (0,-1,Q(0))}
    for (x,z), (g,h,j) in zip(r, zip(y,y[1:],y[2:])):
        second = j-2*h+g
        planes.update(((x,z,k-second), (-x,-z,k+second)))
    # A nonempty polyhedron in the positive quadrant has a vertex.
    vertices = set()
    for (x,z,b), (v,w,d) in combinations(planes,2):
        det = x*w-z*v
        if det:
            a, c = (b*w-z*d)/det, (x*d-b*v)/det
            if all(p*a+q*c <= h for p,q,h in planes):
                vertices.add((a,c))
    if not vertices:
        raise ValueError("Observations contradict the assumed model")
    # A nonzero nonnegative recession ray can be scaled to (t, 1-t).
    row = next(((x,z) for x,z in r if x or z), None)
    t = Q(0) if row is None else (Q(-row[1], row[0]-row[1])
                                   if row[0] != row[1] else None)
    unbounded = t is not None and 0 <= t <= 1 and all(
        x*t+z*(1-t) == 0 for x,z in r)
    lo = min(vertices, key=lambda v:(sum(v),v))
    hi = None if unbounded else max(vertices, key=lambda v:(sum(v),v))
    return Bound(sum(lo), None if hi is None else sum(hi), lo, hi)


def outlet(states, baseline, immediate, lag):
    a, c = exact(immediate), exact(lag)
    return [exact(b)-a*u-c*v for b,u,v in zip(baseline,states[1:],states)]


ALTERNATING = (0,1,0,1,0,1,0,1)
PAIRED = (0,1,1,0,0,1,1,0)


if __name__ == "__main__":
    for label, states in [("alternating",ALTERNATING),("paired",PAIRED)]:
        y = outlet(states, [420,421,422,423,424,425,426], 8, 4)
        r = bounds(states, y, 1)
        print(f"{label:11s} outlet: {','.join(map(str,y))} ppm")
        print(f"  steady contrast: [{r.low}, {r.high if r.high is not None else 'unbounded'}] ppm")
        print(f"  endpoint gains (immediate, lag): {r.low_gains}, {r.high_gains}")
