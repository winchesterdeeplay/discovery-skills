import itertools
import unittest
from cases import incremental, batches, replay, schedule
from skills.discovery.scripts.frontier import solve, guided


class Validation(unittest.TestCase):
    def test_exact(self):
        spec = dict(budget=2, items=[[0,1,1],[2,4,0],[2,0,4]])
        result = solve(spec)
        self.assertTrue(result['exhaustive'])
        self.assertEqual(result['evaluations'], 8)
        self.assertEqual([(p['objectives'], p['cost']) for p in result['frontier']],
                         [((5,1),2), ((1,5),2)])
        self.assertEqual(solve(spec, 7)['method'], 'swap')
        with self.assertRaises(ValueError):
            solve(spec, 7, method='exact')

    def test_bad_spec(self):
        for spec in (None, {}, {'budget': 1}, {'budget': -1, 'items': []}):
            with self.assertRaises(ValueError):
                solve(spec)

    def test_guided_budget(self):
        items = [[0,0,1],[5,1,0],[2,2,2],[4,3,7]]
        for budget in (1, 5, 16, 20):
            calls = []
            def evaluate(mask):
                calls.append(mask)
                return None if mask else (0, 0)
            trace = guided(evaluate, items, 0, budget, 7)
            self.assertEqual(len(set(calls)), min(budget, 16))
            self.assertEqual(calls, list(dict(trace)))
            self.assertEqual(trace, guided(evaluate, items, 0, budget, 7))

    def test_guided_exhaustion(self):
        spec = dict(budget=3, items=[[1,4,1],[3,2,7],[1,1,2]])
        self.assertEqual(solve(spec, method='guided')['frontier'], solve(spec)['frontier'])

    def test_stale_create(self):
        events = [(1,2,False), (1,1,True), (1,3,True), (1,3,True)]
        self.assertEqual(list(incremental(events)), [0,0,1,1])
        self.assertEqual(list(incremental(events, False))[1], 1)
        for perm in itertools.permutations(events):
            self.assertEqual(list(incremental(perm)), [replay(perm[:i]) for i in range(1,5)])

    def test_order(self):
        self.assertEqual(batches([4,1,3,4], 2), (2,[16,1,9,16]))
        self.assertEqual(batches([], 2), (0,[]))

    def test_schedule_oracle(self):
        for jobs in itertools.product(range(1,6), repeat=5):
            best = min(max(s, sum(jobs)-s) for s in
                       (sum(a*b for a,b in zip(jobs,mask))
                        for mask in itertools.product(range(2),repeat=5)))
            self.assertEqual(schedule(jobs, True), best)

    def test_counterexamples(self):
        from challenges import score
        for case, good, bad in [
            ('reads', [3,1,2], [1,2,3]),
            ('events', [[2,False],[1,True]], [[1,True],[2,False]]),
            ('packing', [6,5,3,2,2,2], [10,2,2,2,2,2]),
            ('schedule', [3,3,2,2,2], [1,2,3,4,5]),
        ]:
            self.assertTrue(score(case, good))
            for invalid in (bad, None, [], {}, [True,2,1], [[1,0],[2,1]]):
                self.assertFalse(score(case, invalid))
