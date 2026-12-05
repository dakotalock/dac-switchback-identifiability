import unittest

from boundary_audit import has_motif, replay, run_bounds
from switchback import bounds, outlet


class TestBoundaryAudit(unittest.TestCase):
    def test_counts(self):
        self.assertEqual(replay(), dict(width_2=126, boundary_only=0,
                                        finite_at_least_4=122, unbounded=8))
        for bit in (0, 1):
            with self.subTest(bit=bit):
                self.assertEqual(replay(bit), dict(width_2=142, boundary_only=16,
                                                 finite_at_least_4=110, unbounded=4))

    def test_boundary_only_witness(self):
        u = (1, 1, 0, 0, 0, 0, 0, 0)
        y = outlet((0,) + u, range(420, 428), 10, 10)
        self.assertFalse(has_motif(u))
        self.assertTrue(has_motif((0,) + u))
        known = run_bounds(u, y, 1, pre_run=0)
        self.assertEqual((known.low, known.high), (19, 21))
        unknown = run_bounds(u, y, 1)
        self.assertTrue(unknown.high is None or unknown.high - unknown.low >= 4)
        self.assertEqual(unknown, bounds(u, y[1:], 1))

    def test_unknown_history_first_sample_does_not_affect_result(self):
        u = (0, 1, 1, 0, 0, 1, 1, 0)
        y0 = outlet((0,) + u, range(420, 428), 10, 10)
        y1 = outlet((1,) + u, range(420, 428), 10, 10)
        self.assertNotEqual(y0[0], y1[0])
        self.assertEqual(y0[1:], y1[1:])
        self.assertEqual(run_bounds(u, y0, 1), run_bounds(u, y1, 1))

    def test_bad_history_and_alignment(self):
        with self.assertRaises(ValueError):
            run_bounds([0, 0, 1, 1], [0] * 4, 1, pre_run=2)
        with self.assertRaises(ValueError):
            run_bounds([0, 0, 1, 1], [0] * 3, 1)
